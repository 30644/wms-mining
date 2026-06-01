/**
 * 微信小程序API封装
 * 与PC端共用同一套后端API
 */
const BASE_URL = "http://localhost:8000";

const request = (options) => {
  return new Promise((resolve, reject) => {
    const token = wx.getStorageSync("wms_token");

    wx.request({
      url: BASE_URL + options.url,
      method: options.method || "GET",
      data: options.data || {},
      header: {
        "Content-Type": "application/json",
        Authorization: token ? `Bearer ${token}` : "",
        ...options.header,
      },
      success: (res) => {
        if (res.statusCode === 200) {
          const data = res.data;
          if (data.code === 200 || data.code === 201) {
            resolve(data.data);
          } else {
            wx.showToast({ title: data.message || "请求失败", icon: "none" });
            if (data.code === 401) {
              wx.removeStorageSync("wms_token");
              wx.removeStorageSync("wms_user");
              wx.reLaunch({ url: "/pages/login/login" });
            }
            reject(data);
          }
        } else if (res.statusCode === 401) {
          wx.removeStorageSync("wms_token");
          wx.removeStorageSync("wms_user");
          wx.reLaunch({ url: "/pages/login/login" });
          reject(new Error("未授权"));
        } else {
          wx.showToast({ title: "网络错误", icon: "none" });
          reject(new Error("网络错误"));
        }
      },
      fail: (err) => {
        wx.showToast({ title: "网络错误", icon: "none" });
        reject(err);
      },
    });
  });
};

// ==================== 认证相关 ====================
export const authAPI = {
  login: (data) => request({ url: "/api/auth/login", method: "POST", data }),
  logout: () => request({ url: "/api/auth/logout", method: "POST" }),
  getUserInfo: () => request({ url: "/api/auth/me", method: "GET" }),
};

// ==================== 物料查询 ====================
export const materialAPI = {
  list: (params) =>
    request({ url: "/api/materials", method: "GET", data: params }),
  getByCode: (code) =>
    request({ url: `/api/materials/code/${code}`, method: "GET" }),
  getCategories: () =>
    request({ url: "/api/material-categories", method: "GET" }),
  getDetail: (id) => request({ url: `/api/materials/${id}`, method: "GET" }),
};

// ==================== 库存查询 ====================
export const inventoryAPI = {
  query: (params) =>
    request({ url: "/api/inventory/query", method: "GET", data: params }),
  getDetail: (id) => request({ url: `/api/inventory/${id}`, method: "GET" }),
  getSummary: () => request({ url: "/api/inventory/summary", method: "GET" }),
  getRecords: (params) =>
    request({ url: "/api/inventory/records", method: "GET", data: params }),
};

// ==================== 库房与库位 ====================
export const warehouseAPI = {
  list: (params) =>
    request({ url: "/api/warehouse/warehouses", method: "GET", data: params }),
  getLocations: (params) =>
    request({ url: "/api/warehouse/locations", method: "GET", data: params }),
};

// ==================== 扫码入库 ====================
export const scanInboundAPI = {
  submit: (data) => request({ url: "/api/scan-inbound", method: "POST", data }),
  // 增强版扫码入库（支持会话和多类型）
  enhancedSubmit: (data) => request({ url: "/api/inbound-business/scan-inbound", method: "POST", data }),
  startSession: (data) => request({ url: "/api/inbound-business/scan-session/start", method: "POST", data }),
  submitSession: (sessionId) => request({ url: `/api/inbound-business/scan-session/${sessionId}/submit`, method: "POST" }),
  getSessionList: (params) => request({ url: "/api/inbound-business/scan-sessions", method: "GET", data: params }),
  getSessionDetail: (sessionId) => request({ url: `/api/inbound-business/scan-session/${sessionId}`, method: "GET" }),
  getReceipt: (orderId) => request({ url: `/api/inbound-business/orders/${orderId}/receipt`, method: "GET" }),
};

// ==================== 领料申请 ====================
export const requestAPI = {
  list: (params) =>
    request({ url: "/api/request/list", method: "GET", data: params }),
  create: (data) => request({ url: "/api/request", method: "POST", data }),
  getDetail: (id) => request({ url: `/api/request/${id}`, method: "GET" }),
  cancel: (id) => request({ url: `/api/request/${id}/cancel`, method: "POST" }),
};

// ==================== 退料申请 ====================
export const returnAPI = {
  list: (params) =>
    request({ url: "/api/return/list", method: "GET", data: params }),
  create: (data) => request({ url: "/api/return", method: "POST", data }),
  getDetail: (id) => request({ url: `/api/return/${id}`, method: "GET" }),
};

// ==================== 审批进度 ====================
export const approvalAPI = {
  getPendingList: () =>
    request({ url: "/api/approval/pending", method: "GET" }),
  approve: (id, data) =>
    request({ url: `/api/approval/${id}/approve`, method: "POST", data }),
  reject: (id, data) =>
    request({ url: `/api/approval/${id}/reject`, method: "POST", data }),
  getMyApprovals: (params) =>
    request({ url: "/api/approval/my", method: "GET", data: params }),
  getDetail: (id) => request({ url: `/api/approval/${id}`, method: "GET" }),
};

// ==================== 消息通知 ====================
export const notificationAPI = {
  getList: (params) =>
    request({ url: "/api/notification/list", method: "GET", data: params }),
  getUnreadCount: () =>
    request({ url: "/api/notification/unread-count", method: "GET" }),
  markAsRead: (id) =>
    request({ url: `/api/notification/${id}/read`, method: "POST" }),
  markAllAsRead: () =>
    request({ url: "/api/notification/read-all", method: "POST" }),
};

export default request;
