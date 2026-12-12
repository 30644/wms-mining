// filepath: web-admin/src/api/services.js
import axios from "axios";

const service = axios.create({
  baseURL: process.env.VUE_APP_API_BASE_URL || "",
  timeout: 30000,
  withCredentials: true, // 允许跨域请求携带凭据
});

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("wms_token");
    if (token) {
      config.headers["Authorization"] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

// 响应拦截器
service.interceptors.response.use(
  (response) => {
    const res = response.data;
    if (typeof res.code === "undefined") {
      return response;
    }
    if (res.code === 0 || res.code === 200) {
      return response.data;
    }
    if (res.code === 401) {
      localStorage.removeItem("wms_token");
      localStorage.removeItem("wms_user");
      window.location.href = "/login";
    }
    // 将 detail 验证详情合并到错误消息
    const errorMsg = res.detail
      ? (Array.isArray(res.detail) ? res.detail.join('; ') : res.detail)
      : (res.message || "请求失败");
    return Promise.reject(new Error(errorMsg));
  },
  (error) => {
    // HTTP 401: token expired or invalid
    if (error.response?.status === 401) {
      localStorage.removeItem("wms_token");
      localStorage.removeItem("wms_user");
      localStorage.removeItem("wms_permissions");
      if (window.location.pathname !== '/login') {
        window.location.href = "/login";
      }
    }
    // Extract backend error message (FastAPI detail / custom format)
    const data = error.response?.data;
    let msg = data?.message || data?.detail || error.message;
    if (Array.isArray(msg)) msg = msg.join('; ');
    return Promise.reject(new Error(msg));
  },
);

export default service;

// ==================== 认证相关 ====================
export const authAPI = {
  login: (data) => service.post("/api/auth/login", data),
  logout: () => service.post("/api/auth/logout"),
  getUserInfo: () => service.get("/api/auth/me"),
  changePassword: (data) => service.post("/api/auth/change-password", data),
  verifyPassword: (data) => service.post("/api/auth/verify-password", data),
};

// ==================== 用户管理 ====================
export const userAPI = {
  list: (params) => service.get("/api/users", { params }),
  create: (data) => service.post("/api/users", data),
  update: (data) => service.put(`/api/users/${data.id}`, data),
  disable: (id) => service.post(`/api/users/${id}/disable`),
  enable: (id) => service.post(`/api/users/${id}/enable`),
  resetPwd: (id, data) => service.post(`/api/users/${id}/reset-password`, data || {}),
  getRoles: () => service.get("/api/users/roles"),
  lookup: () => service.get("/api/auth/me"),
};

// ==================== 仓库管理 ====================
export const warehouseAPI = {
  list: (params) => service.get("/api/warehouse/warehouses", { params }),
  create: (data) => service.post("/api/warehouse", data),
  update: (id, data) => service.put(`/api/warehouse/${id}`, data),
  delete: (id) => service.delete(`/api/warehouse/${id}`),
  getLocations: (warehouseId) =>
    service.get("/api/warehouse/locations", {
      params: { warehouse_id: warehouseId },
    }),
  getAllLocations: () =>
    service.get("/api/warehouse/locations", {
      params: { is_active: true, limit: 999 },
    }),
  createLocation: (data) => service.post("/api/warehouse/locations", data),
  updateLocation: (id, data) => service.put(`/api/warehouse/locations/${id}`, data),
  deleteLocation: (id) => service.delete(`/api/warehouse/locations/${id}`),
  getLocationDetail: (id) => service.get(`/api/warehouse/locations/${id}/detail`),
  getShelves: (warehouseId) =>
    service.get("/api/warehouse/shelves", { params: { warehouse_id: warehouseId } }),
  getAreas: (warehouseId) => service.get(`/api/warehouse/${warehouseId}/areas`),
  createArea: (data) => service.post("/api/warehouse/area", data),
  updateArea: (id, data) => service.put(`/api/warehouse/area/${id}`, data),
  deleteArea: (id) => service.delete(`/api/warehouse/area/${id}`),
  getMaterialDistribution: (params) =>
    service.get("/api/warehouse/material-distribution", { params }),
  reorganizeByCategory: (params) =>
    service.post("/api/warehouse/reorganize-by-category", null, { params }),
};

// ==================== 物料管理 ====================
export const materialAPI = {
  list: (params) => service.get("/api/materials", { params }),
  create: (data) => service.post("/api/materials", data),
  update: (id, data) => service.put(`/api/materials/${id}`, data),
  delete: (id) => service.delete(`/api/materials/${id}`),
  getByCode: (code) => service.get(`/api/materials/code/${code}`),
  getCategories: () => service.get("/api/materials/categories"),
  getCategoryList: () => service.get("/api/materials/categories"),
  createCategory: (data) => service.post("/api/materials/categories", data),
  updateCategory: (id, data) =>
    service.put(`/api/materials/categories/${id}`, data),
  deleteCategory: (id, config) => service.delete(`/api/materials/categories/${id}`, config),
  getByCode: (code) => service.get(`/api/materials/code/${code}`),
  importExcel: (formData) =>
    service.post("/api/materials/import", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  exportExcel: (params) =>
    service.get("/api/materials/export", {
      params,
      responseType: "blob",
    }),
  aiSearch: (keyword) => service.post("/api/materials/ai-search", { keyword }),
  emergency: () => service.get("/api/materials/emergency"),
  imageSearch: (file) => {
    const formData = new FormData()
    formData.append("file", file)
    return service.post("/api/materials/image-search", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    })
  },
  imageFeatures: (input) => {
    // input can be a File or a base64 data URL string
    if (typeof input === 'string' && input.startsWith('data:')) {
      const mime = input.split(',')[0].match(/:(.*?);/)?.[1] || 'image/jpeg'
      const bstr = atob(input.split(',')[1])
      const n = bstr.length
      const u8arr = new Uint8Array(n)
      for (let i = 0; i < n; i++) u8arr[i] = bstr.charCodeAt(i)
      const blob = new Blob([u8arr], { type: mime })
      const formData = new FormData()
      formData.append("file", blob, `camera_${Date.now()}.jpg`)
      return service.post("/api/materials/image-search", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      })
    }
    const formData = new FormData()
    formData.append("file", input)
    return service.post("/api/materials/image-search", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    })
  },
  autoFillVolume: (data) => service.patch("/api/materials/auto-fill-volume", data),
};

// ==================== 库存管理 ====================
export const inventoryAPI = {
  query: (params) => service.get("/api/inventory/query", { params }),
  getDetail: (id) => service.get(`/api/inventory/${id}`),
  getByWarehouse: (warehouseId) =>
    service.get(`/api/inventory/warehouse/${warehouseId}`),
  getLedgerSummary: (params) =>
    service.get("/api/inventory-ledger/summary", { params }),
  getDailyTrend: (params) =>
    service.get("/api/inventory-ledger/daily-trend", { params }),
  getConsumptionComparison: (params) => service.get("/api/inventory-ledger/consumption-comparison", { params }),
  getByMaterial: (materialId) =>
    service.get(`/api/inventory/material/${materialId}`),
  getMaterialStockSummary: (materialId) =>
    service.get(`/api/inventory/material/${materialId}/stock-summary`),
  getSummary: () => service.get("/api/inventory/summary"),
  adjust: (data) => service.post("/api/inventory/adjust", data),
  calculateSafetyStock: (data) => service.post("/api/inventory/calculate-safety-stock", data),
};

// ==================== 库存盘点 ====================
export const inventoryCheckAPI = {
  createOrder: (data) => service.post("/api/inventory-check/orders", data),
  getOrderList: (params) =>
    service.get("/api/inventory-check/orders", { params }),
  getOrderDetail: (id) => service.get(`/api/inventory-check/orders/${id}`),
  inputCheckData: (id, data) =>
    service.post(`/api/inventory-check/items/batch-input`, data),
  submitForReview: (id) =>
    service.post(`/api/inventory-check/orders/${id}/submit`),
  reviewOrder: (id, data) =>
    service.post(`/api/inventory-check/orders/${id}/review`, data),
  executeAdjustment: (id) =>
    service.post(`/api/inventory-check/orders/${id}/adjust`),
  cancelOrder: (id) => service.post(`/api/inventory-check/orders/${id}/cancel`),
  getCheckItems: (orderId) =>
    service.get(`/api/inventory-check/orders/${orderId}/items`),
  exportCheckResult: (id) =>
    service.get(`/api/inventory-check/orders/${id}/export`, {
      responseType: "blob",
    }),
};

// ==================== 库存预警 ====================
export const inventoryAlertAPI = {
  getConfigs: () => service.get("/api/inventory-alert/configs"),
  createConfig: (data) => service.post("/api/inventory-alert/configs", data),
  updateConfig: (id, data) =>
    service.put(`/api/inventory-alert/configs/${id}`, data),
  deleteConfig: (id) => service.delete(`/api/inventory-alert/configs/${id}`),
  getAlertList: (params) =>
    service.get("/api/inventory-alert/alerts", { params }),
  processAlert: (id, data) =>
    service.post(`/api/inventory-alert/alerts/${id}/process`, data),
  getStatistics: () => service.get("/api/inventory-alert/statistics"),
  generateAlerts: () => service.post("/api/inventory-alert/generate"),
};

// ==================== 库存台账 ====================
export const inventoryLedgerAPI = {
  getLedgerList: (params) =>
    service.get("/api/inventory-ledger/records", { params }),
  getMaterialTrace: (materialId, params) =>
    service.get(`/api/inventory-ledger/material/${materialId}/trace`, {
      params,
    }),
  getInventorySummary: (params) =>
    service.get("/api/inventory-ledger/summary", { params }),
  getInventoryTrend: (params) =>
    service.get("/api/inventory-ledger/trend", { params }),
  exportLedger: (data) =>
    service.post("/api/inventory-ledger/export", data),
  getSnapshots: (params) =>
    service.get("/api/inventory-ledger/snapshots", { params }),
  createSnapshot: (data) =>
    service.post("/api/inventory-ledger/snapshots", data),
};

// ==================== 入库管理 ====================
export const inboundAPI = {
  list: (params) => service.get("/api/inbound-business/orders", { params }),
  create: (data) => service.post("/api/inbound-business/orders", data),
  createAndSubmit: (data) =>
    service.post("/api/inbound-business/orders/create-and-submit", data),
  getDetail: (id) => service.get(`/api/inbound-business/orders/${id}`),
  submit: (id) => service.post(`/api/inbound-business/orders/${id}/submit`),
  approve: (id, data) => service.post(`/api/inbound-business/orders/${id}/receiving-review`, data),
  execute: (id, data) => service.post(`/api/inbound-business/orders/${id}/warehouse-confirm`, data),
  cancel: (id, data) => service.post(`/api/inbound-business/orders/${id}/cancel`, data),
  // 扫码入库
  scanInbound: (data) => service.post("/api/inbound-business/scan-inbound", data),
  startScanSession: (data) => service.post("/api/inbound-business/scan-session/start", data),
  submitScanSession: (sessionId) => service.post(`/api/inbound-business/scan-session/${sessionId}/submit`),
  getScanSessionList: (params) => service.get("/api/inbound-business/scan-sessions", { params }),
  getScanSessionDetail: (sessionId) => service.get(`/api/inbound-business/scan-session/${sessionId}`),
  getInboundReceipt: (orderId) => service.get(`/api/inbound-business/orders/${orderId}/receipt`),
  // 入库后审核
  inboundReview: (id, data) => service.post(`/api/inbound-business/orders/${id}/inbound-review`, data),
  // CSV批量导入
  importExcel: (formData) => service.post("/api/inbound-business/orders/import", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  }),
  // 智能库位推荐
  recommendLocations: (params) => service.get("/api/inbound-business/location-recommend", { params }),
};

// ==================== 出库管理 ====================
export const outboundAPI = {
  list: (params) => service.get("/api/outbound-business/orders", { params }),
  create: (data) => service.post("/api/outbound-business/orders", data),
  createAndSubmit: (data) =>
    service.post("/api/outbound-business/create-and-submit", data),
  update: (id, data) => service.put(`/api/outbound-business/orders/${id}`, data),
  delete: (id) => service.delete(`/api/outbound-business/orders/${id}`),
  getDetail: (id) => service.get(`/api/outbound-business/orders/${id}`),
  submit: (id) => service.post(`/api/outbound-business/orders/${id}/submit`),
  approve: (id, data) => service.post(`/api/outbound-business/orders/${id}/approve`, data || {action: 'approve'}),
  execute: (id) => service.post(`/api/outbound-business/orders/${id}/execute`),
  cancel: (id, data) => service.post(`/api/outbound-business/orders/${id}/cancel`, data || {}),
  fifoRecommend: (params) => service.get("/api/outbound-business/fifo-recommend", { params }),
  // 拣货单/PDA
  getPickingOrders: (params) => service.get("/api/outbound-business/picking/orders", { params }),
  verifyPickingItem: (orderId, materialCode) =>
    service.post(`/api/outbound-business/picking/${orderId}/verify-item?material_code=${materialCode}`),
  completePicking: (orderId) =>
    service.post(`/api/outbound-business/picking/${orderId}/complete`),
};

// ==================== 需求申请 ====================
export const requestAPI = {
  list: (params) => service.get("/api/requests/material-requests", { params }),
  create: (data) => service.post("/api/requests/material-requests", data),
  createAndSubmit: (data) => service.post("/api/requests/material-requests/create-and-submit", data),
  update: (id, data) => service.put(`/api/requests/material-requests/${id}`, data),
  delete: (id) => service.delete(`/api/requests/material-requests/${id}`),
  getDetail: (id) => service.get(`/api/requests/material-requests/${id}`),
  submit: (id) => service.post(`/api/requests/material-requests/${id}/submit`),
  approve: (id, data) => service.post(`/api/requests/material-requests/${id}/leader-approval?action=approve`, data || {}),
  reject: (id, data) => service.post(`/api/requests/material-requests/${id}/leader-approval?action=reject`, data || {}),
  teamLeaderApprove: (id, data) => service.post(`/api/requests/material-requests/${id}/team-leader-approval?action=approve`, data || {}),
  teamLeaderReject: (id, data) => service.post(`/api/requests/material-requests/${id}/team-leader-approval?action=reject`, data || {}),
  cancel: (id) => service.post(`/api/requests/material-requests/${id}/cancel`),
  emergencyOutbound: (data) => service.post("/api/requests/material-requests/emergency-outbound", data),
};

// ==================== 调拨管理 ====================
export const transferAPI = {
  list: (params) => service.get("/api/transfer/list", { params }),
  create: (data) => service.post("/api/transfer", data),
  createAndSubmit: (data) =>
    service.post("/api/transfer/create-and-submit", data),
  update: (id, data) => service.put(`/api/transfer/${id}`, data),
  delete: (id) => service.delete(`/api/transfer/${id}`),
  getDetail: (id) => service.get(`/api/transfer/${id}`),
  submit: (id) => service.post(`/api/transfer/${id}/submit`),
  approve: (id, data) => service.post(`/api/transfer/${id}/approve`, data),
  execute: (id) => service.post(`/api/transfer/${id}/execute`),
  cancel: (id) => service.post(`/api/transfer/${id}/cancel`),
};

// ==================== 报废管理 ====================
export const scrapAPI = {
  list: (params) => service.get("/api/scrap/list", { params }),
  create: (data) => service.post("/api/scrap", data),
  createAndSubmit: (data) => service.post("/api/scrap/create-and-submit", data),
  update: (id, data) => service.put(`/api/scrap/${id}`, data),
  delete: (id) => service.delete(`/api/scrap/${id}`),
  getDetail: (id) => service.get(`/api/scrap/${id}`),
  submit: (id) => service.post(`/api/scrap/${id}/submit`),
  approve: (id) => service.post(`/api/scrap/${id}/approve`),
  execute: (id) => service.post(`/api/scrap/${id}/execute`),
  cancel: (id) => service.post(`/api/scrap/${id}/cancel`),
};

// ==================== 退货管理 ====================
export const returnAPI = {
  list: (params) => service.get("/api/return/list", { params }),
  create: (data) => service.post("/api/return", data),
  createAndSubmit: (data) =>
    service.post("/api/return/create-and-submit", data),
  update: (id, data) => service.put(`/api/return/${id}`, data),
  delete: (id) => service.delete(`/api/return/${id}`),
  getDetail: (id) => service.get(`/api/return/${id}`),
  approve: (id) => service.post(`/api/return/${id}/approve`),
  execute: (id) => service.post(`/api/return/${id}/execute`),
  cancel: (id) => service.post(`/api/return/${id}/cancel`),
};

// ==================== 角色管理 ====================
export const roleAPI = {
  // 获取所有角色及其权限
  list: (params) => service.get("/api/users/roles", { params }),
  // 获取系统所有可分配权限
  getPermissions: () => service.get("/api/users/permissions"),
  // 更新指定角色的权限
  updatePermissions: (role, permissions) =>
    service.put(`/api/users/roles/${role}/permissions`, { permissions }),
  // 创建自定义角色
  create: (data) => service.post("/api/users/roles", data),
  // 更新角色信息（名称、描述）
  update: (role, data) => service.put(`/api/users/roles/${role}`, data),
  // 删除自定义角色
  delete: (role, params) => service.delete(`/api/users/roles/${role}`, { params }),
};

// ==================== NC同步 ====================
export const ncAPI = {
  list: (params) => service.get("/api/nc/sync-log", { params }),
  sync: () => service.post("/api/nc/sync"),
  saveConfig: (data) => service.post("/api/nc/config", data),
  getConfig: () => service.get("/api/nc/config"),
  getSyncStats: () => service.get("/api/nc/sync-stats"),
};

// ==================== 库存周转率 ====================
export const turnoverAPI = {
  getList: (params) => service.get("/api/report/turnover", { params }),
  getDetail: (materialId, params) => service.get(`/api/report/turnover/${materialId}`, { params }),
};

// ==================== 审批中心 ====================
export const approvalAPI = {
  getList: (params) => service.get("/api/approval/list", { params }),
  getPendingList: (params) => service.get("/api/approval/pending", { params }),
  getProcessedList: (params) =>
    service.get("/api/approval/processed", { params }),
  getMyApprovals: (params) => service.get("/api/approval/my", { params }),
  getHistory: (id) => service.get(`/api/approval/${id}/history`),
  approve: (data) =>
    service.post(`/api/approval/${data.id}/approve`, {
      action: data.action,
      comment: data.comment,
    }),
  reject: (data) =>
    service.post(`/api/approval/${data.id}/reject`, { comment: data.comment }),
  batchApprove: (ids, data) =>
    service.post("/api/approval/batch-approve", { ids, ...data }),
  batchReject: (ids, data) =>
    service.post("/api/approval/batch-reject", { ids, ...data }),
};

// ==================== 采购清单 ====================
export const purchaseAPI = {
  list: (params) => service.get("/api/purchases", { params }),
  create: (data) => service.post("/api/purchases", data),
  getDetail: (id) => service.get(`/api/purchases/${id}`),
  approve: (id, data) => service.post(`/api/purchases/${id}/approve`, data),
  execute: (id, data) => service.post(`/api/purchases/${id}/execute`, data || {}),
  cancel: (id, params) => service.post(`/api/purchases/${id}/cancel`, null, { params }),
  getStatuses: () => service.get("/api/purchase-statuses"),
};

// ==================== 供应商管理 ====================
export const supplierAPI = {
  list: (params) => service.get("/api/supplier/list", { params }),
  create: (data) => service.post("/api/supplier", data),
  update: (id, data) => service.put(`/api/supplier/${id}`, data),
  delete: (id) => service.delete(`/api/supplier/${id}`),
  getDetail: (id) => service.get(`/api/supplier/${id}`),
  // 供应商评估
  createEvaluation: (data) => service.post("/api/supplier-evaluation/create", data),
  getEvaluationList: (params) => service.get("/api/supplier-evaluation/list", { params }),
  getAvgScore: (params) => service.get("/api/supplier-evaluation/avg-score", { params }),
};

// ==================== 部门人员 ====================
export const departmentAPI = {
  list: (params) => service.get("/api/department/list", { params }),
  create: (data) => service.post("/api/department", data),
  update: (id, data) => service.put(`/api/department/${id}`, data),
  delete: (id) => service.delete(`/api/department/${id}`),
};

export const employeeAPI = {
  list: (params) => service.get("/api/employee/list", { params }),
  create: (data) => service.post("/api/employee", data),
  update: (id, data) => service.put(`/api/employee/${id}`, data),
  delete: (id) => service.delete(`/api/employee/${id}`),
};

// ==================== 报表统计 ====================
export const reportAPI = {
  // 库存统计
  getInventorySummary: (params) =>
    service.get("/api/report/inventory-summary", { params }),
  getInventoryTrend: (params) =>
    service.get("/api/report/inventory-trend", { params }),
  // 入出库统计
  getInboundSummary: (params) =>
    service.get("/api/report/inbound-summary", { params }),
  getOutboundSummary: (params) =>
    service.get("/api/report/outbound-summary", { params }),
  // 呆滞物料
  getSlowMoving: (params) => service.get("/api/report/slow-moving", { params }),
  getDataReconciliation: (params) => {
    const clean = {}
    if (params.warehouse_id) clean.warehouse_id = params.warehouse_id
    if (params.month) clean.month = params.month
    return service.get("/api/report/reconciliation", { params: clean })
  },
  syncNCData: (params) => {
    const clean = {}
    if (params.warehouse_id) clean.warehouse_id = params.warehouse_id
    return service.post("/api/report/sync-nc", null, { params: clean })
  },
  // 库龄分析
  getInventoryAge: (params) =>
    service.get("/api/report/inventory-age", { params }),
  getInboundStats: (params) =>
    service.get("/api/report/inbound-stats", { params }),
  getOutboundStats: (params) =>
    service.get("/api/report/outbound-stats", { params }),
  // 导出报表
  exportReport: (type, params) =>
    service.get(`/api/report/export/${type}`, {
      params,
      responseType: "blob",
    }),
  exportSlowMoving: (params) =>
    service.get("/api/report/slow-moving/export", {
      params,
      responseType: "blob",
    }),
  // 报表仪表盘
  dashboard: () => service.get("/api/report/dashboard"),
  yoyMom: () => service.get("/api/report/yoy-mom"),
  sparkline: () => service.get("/api/report/sparkline"),
  consumptionTrend: (params) => service.get("/api/report/consumption-trend", { params }),
  departmentComparison: (params) => service.get("/api/report/department-comparison", { params }),
  outboundFrequency: (params) => service.get("/api/report/outbound-frequency", { params }),
  abcAnalysis: (params) => service.get("/api/report/abc-analysis", { params }),
  procurementOntime: () => service.get("/api/report/procurement-ontime"),
  procurementCycle: (params) => service.get("/api/report/procurement-cycle", { params }),
  inventoryValue: (params) => service.get("/api/report/inventory-value", { params }),
  calendarHeatmap: (params) => service.get("/api/report/calendar-heatmap", { params }),
  departmentCost: (params) => service.get("/api/report/department-cost", { params }),
};

// ==================== 系统日志 ====================
export const logAPI = {
  list: (params) => service.get("/api/logs", { params }),
  getOperationLogs: (params) => service.get("/api/logs/operation", { params }),
  exportLogs: (params) =>
    service.get("/api/logs/export", {
      params,
      responseType: "blob",
    }),
};

// ==================== 通知消息 ====================
export const notificationAPI = {
  list: (params) => service.get("/api/notifications", { params }),
  unreadCount: () => service.get("/api/notifications/unread-count"),
  markRead: (id) => service.put(`/api/notifications/${id}/read`),
  markAllRead: () => service.put("/api/notifications/read-all"),
};

// ==================== 设备管理 ====================
export const equipmentAPI = {
  list: (params) => service.get("/api/equipment", { params }),
  create: (data) => service.post("/api/equipment", data),
  update: (id, data) => service.put(`/api/equipment/${id}`, data),
  delete: (id) => service.delete(`/api/equipment/${id}`),
};

// ==================== 采购管理 ====================
export const procurementAPI = {
  list: (params) => service.get("/api/procurement", { params }),
  create: (data) => service.post("/api/procurement", data),
  getDashboard: () => service.get("/api/procurement/dashboard"),
};

// ==================== 数据备份 ====================
export const backupAPI = {
  list: () => service.get("/api/backup/list"),
  create: () => service.post("/api/backup/create"),
  restore: (id) => service.post(`/api/backup/${id}/restore`),
  download: (id) => service.get(`/api/backup/${id}/download`, { responseType: "blob" }),
  delete: (filename) => service.delete(`/api/backup/${filename}`),
};

// ==================== 二维码 ====================
export const qrcodeAPI = {
  generate: (params) => service.get("/api/qrcode/generate", { params }),
  scan: (code) => service.get(`/api/qrcode/scan/${code}`),
};
