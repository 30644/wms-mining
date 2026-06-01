// filepath: web-admin/src/router/index.js
import { createRouter, createWebHistory } from "vue-router";
import { useStore } from "../stores";
import { filterMenusByRole, ROLES } from "../config/permissions";

// 路由懒加载
const Login = () => import("../views/login/Login.vue");
const MainLayout = () => import("../views/layout/MainLayout.vue");
const Dashboard = () => import("../views/dashboard/Dashboard.vue");
const MaterialList = () => import("../views/material/MaterialList.vue");
const MaterialCategory = () => import("../views/material/MaterialCategory.vue");
const WarehouseList = () => import("../views/warehouse/WarehouseList.vue");
const LocationManage = () => import("../views/warehouse/LocationManage.vue");
const MaterialDistribution = () => import("../views/warehouse/MaterialDistribution.vue");
const SupplierList = () => import("../views/supplier/SupplierList.vue");
const SupplierEvaluation = () => import("../views/supplier/SupplierEvaluation.vue");
const DepartmentList = () => import("../views/system/DepartmentList.vue");
const CurrentInventoryDashboard = () =>
  import("../views/inventory/CurrentInventoryDashboard.vue");
const InventoryCheck = () => import("../views/inventory/InventoryCheck.vue");
const InventoryAlert = () => import("../views/inventory/InventoryAlert.vue");
const InventoryLedger = () => import("../views/inventory/InventoryLedger.vue");
const DemandForecast = () => import("../views/inventory/DemandForecast.vue");
const InboundList = () => import("../views/inbound/InboundList.vue");
const InboundCreate = () => import("../views/inbound/InboundCreate.vue");
const OutboundList = () => import("../views/outbound/OutboundList.vue");
const OutboundCreate = () => import("../views/outbound/OutboundCreate.vue");
const RequestList = () => import("../views/request/RequestList.vue");
const RequestCreate = () => import("../views/request/RequestCreate.vue");
const TransferList = () => import("../views/transfer/TransferList.vue");
const TransferCreate = () => import("../views/transfer/TransferCreate.vue");
const ScrapList = () => import("../views/scrap/ScrapList.vue");
const ScrapCreate = () => import("../views/scrap/ScrapCreate.vue");
const ReturnList = () => import("../views/return/ReturnList.vue");
const ReturnCreate = () => import("../views/return/ReturnCreate.vue");
const ApprovalList = () => import("../views/approval/ApprovalList.vue");
const SlowMoving = () => import("../views/report/SlowMoving.vue");
const DataReconciliation = () =>
  import("../views/report/DataReconciliation.vue");
const InventorySummary = () => import("../views/report/InventorySummary.vue");
const NCSync = () => import("../views/nc/NCSync.vue");
const InventoryTurnover = () =>
  import("../views/report/InventoryTurnover.vue");
const InventoryAge = () => import("../views/report/InventoryAge.vue");
const UserList = () => import("../views/system/UserList.vue");
const RoleList = () => import("../views/system/RoleList.vue");
const OperationLog = () => import("../views/system/OperationLog.vue");
const Profile = () => import("../views/profile/Profile.vue");
const ReportDashboard = () => import("../views/report/ReportDashboard.vue");
const FullScreenDashboard = () => import("../views/report/FullScreenDashboard.vue");
const DepartmentCost = () => import("../views/report/DepartmentCost.vue");
const OutboundReport = () => import("../views/report/OutboundReport.vue");
const TurnoverReport = () => import("../views/report/TurnoverReport.vue");
const SlowMovingReport = () => import("../views/report/SlowMovingReport.vue");
const WarehouseMap = () => import("../views/warehouse/WarehouseMap.vue");
const LocationScanPick = () => import("../views/outbound/LocationScanPick.vue");
const QuickRequisition = () => import("../views/outbound/QuickRequisition.vue");
const PostApprovalList = () => import("../views/outbound/PostApprovalList.vue");
const EmergencyMaterial = () => import("../views/inventory/EmergencyMaterial.vue");
const EquipmentList = () => import("../views/equipment/EquipmentList.vue");
const ProcurementCreate = () => import("../views/procurement/ProcurementCreate.vue");
const ProcurementDashboard = () => import("../views/procurement/ProcurementDashboard.vue");
const ProcurementList = () => import("../views/procurement/ProcurementList.vue");
const RepairKitCreate = () => import("../views/repair_kit/RepairKitCreate.vue");
const RepairKitList = () => import("../views/repair_kit/RepairKitList.vue");
const DataBackup = () => import("../views/system/DataBackup.vue");
const NotificationList = () => import("../views/system/NotificationList.vue");

// 静态路由配置
const staticRoutes = [
  {
    path: "/login",
    name: "Login",
    component: Login,
    meta: { title: "登录", public: true },
  },
  {
    path: "/",
    name: "Root",
    component: MainLayout,
    redirect: "/dashboard",
    children: [],
  },
];

// 业务路由配置
const businessRoutes = [
  {
    path: "/dashboard",
    name: "Dashboard",
    component: Dashboard,
    meta: { title: "工作台", requiresAuth: true, permission: "" },
  },
  {
    path: "/profile",
    name: "Profile",
    component: Profile,
    meta: { title: "个人中心", requiresAuth: true, permission: "" },
  },
  // 物料管理
  {
    path: "/material",
    name: "Material",
    redirect: "/material/list",
    meta: { title: "物料管理", requiresAuth: true },
  },
  {
    path: "/material/list",
    name: "MaterialList",
    component: MaterialList,
    meta: {
      title: "物料列表",
      requiresAuth: true,
      permission: "material:list",
    },
  },
  {
    path: "/material/category",
    name: "MaterialCategory",
    component: MaterialCategory,
    meta: {
      title: "物料分类",
      requiresAuth: true,
      permission: "material:list",
    },
  },
  // 仓库管理
  {
    path: "/warehouse",
    name: "Warehouse",
    redirect: "/warehouse/list",
    meta: { title: "仓库管理", requiresAuth: true },
  },
  {
    path: "/warehouse/list",
    name: "WarehouseList",
    component: WarehouseList,
    meta: {
      title: "仓库列表",
      requiresAuth: true,
      permission: "warehouse:list",
    },
  },
  {
    path: "/warehouse/locations/:warehouseId",
    name: "LocationManage",
    component: LocationManage,
    meta: {
      title: "库位管理",
      requiresAuth: true,
      permission: "warehouse:list",
    },
  },
  {
    path: "/warehouse/material-distribution",
    name: "MaterialDistribution",
    component: MaterialDistribution,
    meta: {
      title: "物料位置分布",
      requiresAuth: true,
      permission: "warehouse:list",
    },
  },
  // 供应商管理
  {
    path: "/supplier",
    name: "Supplier",
    redirect: "/supplier/list",
    meta: { title: "供应商管理", requiresAuth: true },
  },
  {
    path: "/supplier/list",
    name: "SupplierList",
    component: SupplierList,
    meta: {
      title: "供应商列表",
      requiresAuth: true,
      permission: "supplier:list",
    },
  },
  {
    path: "/supplier/evaluation",
    name: "SupplierEvaluation",
    component: SupplierEvaluation,
    meta: {
      title: "供应商评估",
      requiresAuth: true,
      permission: "supplier:list",
    },
  },
  // 部门人员
  {
    path: "/department",
    name: "Department",
    redirect: "/department/list",
    meta: { title: "部门人员", requiresAuth: true },
  },
  {
    path: "/department/list",
    name: "DepartmentList",
    component: DepartmentList,
    meta: {
      title: "部门列表",
      requiresAuth: true,
      permission: "department:list",
    },
  },
  // 库存管理
  {
    path: "/inventory",
    name: "Inventory",
    redirect: "/inventory/dashboard",
    meta: { title: "库存管理", requiresAuth: true },
  },
  {
    path: "/inventory/dashboard",
    name: "CurrentInventoryDashboard",
    component: CurrentInventoryDashboard,
    meta: {
      title: "现存量展示",
      requiresAuth: true,
      permission: "inventory:query",
    },
  },
  {
    path: "/inventory/check",
    name: "InventoryCheck",
    component: InventoryCheck,
    meta: {
      title: "库存盘点",
      requiresAuth: true,
      permission: "inventory_check:list",
    },
  },
  {
    path: "/inventory/alert",
    name: "InventoryAlert",
    component: InventoryAlert,
    meta: {
      title: "库存预警",
      requiresAuth: true,
      permission: "inventory_alert:list",
    },
  },
  {
    path: "/inventory/ledger",
    name: "InventoryLedger",
    component: InventoryLedger,
    meta: {
      title: "库存台账",
      requiresAuth: true,
      permission: "inventory:query",
    },
  },
  {
    path: "/inventory/demand-forecast",
    name: "DemandForecast",
    component: DemandForecast,
    meta: {
      title: "需求预测",
      requiresAuth: true,
      permission: "inventory:query",
    },
  },
  // 入库管理
  {
    path: "/inbound",
    name: "Inbound",
    redirect: "/inbound/list",
    meta: { title: "入库", requiresAuth: true },
  },
  {
    path: "/inbound/list",
    name: "InboundList",
    component: InboundList,
    meta: {
      title: "入库单列表",
      requiresAuth: true,
      permission: "inbound:list",
    },
  },
  {
    path: "/inbound/create",
    name: "InboundCreate",
    component: InboundCreate,
    meta: {
      title: "创建入库单",
      requiresAuth: true,
      permission: "inbound:create",
    },
  },
  {
    path: "/inbound/edit/:id",
    name: "InboundEdit",
    component: InboundCreate,
    meta: {
      title: "编辑入库单",
      requiresAuth: true,
      permission: "inbound:update",
    },
  },
  // 出库管理
  {
    path: "/outbound",
    name: "Outbound",
    redirect: "/outbound/list",
    meta: { title: "出库领料", requiresAuth: true },
  },
  {
    path: "/outbound/list",
    name: "OutboundList",
    component: OutboundList,
    meta: {
      title: "出库单列表",
      requiresAuth: true,
      permission: "outbound:list",
    },
  },
  {
    path: "/outbound/create",
    name: "OutboundCreate",
    component: OutboundCreate,
    meta: {
      title: "创建出库单",
      requiresAuth: true,
      permission: "outbound:create",
    },
  },
  {
    path: "/outbound/edit/:id",
    name: "OutboundEdit",
    component: OutboundCreate,
    meta: {
      title: "编辑出库单",
      requiresAuth: true,
      permission: "outbound:update",
    },
  },
  {
    path: "/outbound/picking",
    name: "OutboundPicking",
    component: () => import("../views/outbound/OutboundPicking.vue"),
    meta: {
      title: "拣货出库",
      requiresAuth: true,
      permission: "outbound:create",
    },
  },
  // 需求申请
  {
    path: "/request",
    name: "Request",
    redirect: "/request/list",
    meta: { title: "需求申请", requiresAuth: true },
  },
  {
    path: "/request/list",
    name: "RequestList",
    component: RequestList,
    meta: { title: "需求列表", requiresAuth: true, permission: "request:list" },
  },
  {
    path: "/request/create",
    name: "RequestCreate",
    component: RequestCreate,
    meta: {
      title: "创建需求",
      requiresAuth: true,
      permission: "request:create",
    },
  },
  // 调拨管理
  {
    path: "/transfer",
    name: "Transfer",
    redirect: "/transfer/list",
    meta: { title: "库存调拨", requiresAuth: true },
  },
  {
    path: "/transfer/list",
    name: "TransferList",
    component: TransferList,
    meta: {
      title: "调拨单列表",
      requiresAuth: true,
      permission: "transfer:list",
    },
  },
  {
    path: "/transfer/create",
    name: "TransferCreate",
    component: TransferCreate,
    meta: {
      title: "创建调拨单",
      requiresAuth: true,
      permission: "transfer:create",
    },
  },
  // 报废管理
  {
    path: "/scrap",
    name: "Scrap",
    redirect: "/scrap/list",
    meta: { title: "报废退库", requiresAuth: true },
  },
  {
    path: "/scrap/list",
    name: "ScrapList",
    component: ScrapList,
    meta: { title: "报废单列表", requiresAuth: true, permission: "scrap:list" },
  },
  {
    path: "/scrap/create",
    name: "ScrapCreate",
    component: ScrapCreate,
    meta: {
      title: "创建报废单",
      requiresAuth: true,
      permission: "scrap:create",
    },
  },
  // 退货管理
  {
    path: "/return",
    name: "Return",
    redirect: "/return/list",
    meta: { title: "退货管理", requiresAuth: true },
  },
  {
    path: "/return/list",
    name: "ReturnList",
    component: ReturnList,
    meta: {
      title: "退货单列表",
      requiresAuth: true,
      permission: "return:list",
    },
  },
  {
    path: "/return/create",
    name: "ReturnCreate",
    component: ReturnCreate,
    meta: {
      title: "创建退货单",
      requiresAuth: true,
      permission: "return:create",
    },
  },
  // 采购清单
  {
    path: "/purchase",
    name: "Purchase",
    redirect: "/purchase/list",
    meta: { title: "采购清单", requiresAuth: true },
  },
  {
    path: "/purchase/list",
    name: "PurchaseList",
    component: () => import("../views/purchase/PurchaseList.vue"),
    meta: {
      title: "采购清单列表",
      requiresAuth: true,
      permission: "purchase:list",
    },
  },
  // 审批中心
  {
    path: "/approval",
    name: "Approval",
    redirect: "/approval/list",
    meta: { title: "审批中心", requiresAuth: true },
  },
  {
    path: "/approval/list",
    name: "ApprovalList",
    component: ApprovalList,
    meta: {
      title: "审批列表",
      requiresAuth: true,
      permission: "approval:view",
    },
  },
  // 数据报表
  {
    path: "/report",
    name: "Report",
    redirect: "/report/summary",
    meta: { title: "数据报表", requiresAuth: true },
  },
  {
    path: "/report/summary",
    name: "InventorySummary",
    component: InventorySummary,
    meta: { title: "库存汇总", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/slow-moving",
    name: "SlowMoving",
    component: SlowMoving,
    meta: { title: "呆滞物料", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/reconciliation",
    name: "DataReconciliation",
    component: DataReconciliation,
    meta: { title: "数据对账", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/turnover",
    name: "InventoryTurnover",
    component: InventoryTurnover,
    meta: { title: "周转率分析", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/inventory-age",
    name: "InventoryAge",
    component: InventoryAge,
    meta: { title: "库龄分析", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/dashboard",
    name: "ReportDashboard",
    component: ReportDashboard,
    meta: { title: "报表仪表盘", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/fullscreen",
    name: "FullScreenDashboard",
    component: FullScreenDashboard,
    meta: { title: "全屏数据大屏", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/department-cost",
    name: "DepartmentCost",
    component: DepartmentCost,
    meta: { title: "部门领料成本", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/outbound",
    name: "OutboundReport",
    component: OutboundReport,
    meta: { title: "出库分析报告", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/turnover-detail",
    name: "TurnoverReport",
    component: TurnoverReport,
    meta: { title: "周转率详情", requiresAuth: true, permission: "report:view" },
  },
  {
    path: "/report/slow-moving-detail",
    name: "SlowMovingReport",
    component: SlowMovingReport,
    meta: { title: "呆滞物料详情", requiresAuth: true, permission: "report:view" },
  },
  // 仓库地图
  {
    path: "/warehouse/map",
    name: "WarehouseMap",
    component: WarehouseMap,
    meta: { title: "仓库地图", requiresAuth: true, permission: "warehouse:list" },
  },
  // 快捷操作
  {
    path: "/outbound/quick",
    name: "QuickRequisition",
    component: QuickRequisition,
    meta: { title: "快速领料", requiresAuth: true, permission: "outbound:create" },
  },
  {
    path: "/outbound/scan-pick",
    name: "LocationScanPick",
    component: LocationScanPick,
    meta: { title: "扫码拣货", requiresAuth: true, permission: "outbound:create" },
  },
  {
    path: "/outbound/post-approval",
    name: "PostApprovalList",
    component: PostApprovalList,
    meta: { title: "出库后审批", requiresAuth: true, permission: "outbound:approve" },
  },
  // 应急物资
  {
    path: "/inventory/emergency",
    name: "EmergencyMaterial",
    component: EmergencyMaterial,
    meta: { title: "应急物资", requiresAuth: true, permission: "inventory:query" },
  },
  // 设备管理
  {
    path: "/equipment",
    name: "Equipment",
    redirect: "/equipment/list",
    meta: { title: "设备管理", requiresAuth: true },
  },
  {
    path: "/equipment/list",
    name: "EquipmentList",
    component: EquipmentList,
    meta: { title: "设备列表", requiresAuth: true, permission: "equipment:list" },
  },
  // 采购管理
  {
    path: "/procurement",
    name: "Procurement",
    redirect: "/procurement/dashboard",
    meta: { title: "采购管理", requiresAuth: true },
  },
  {
    path: "/procurement/dashboard",
    name: "ProcurementDashboard",
    component: ProcurementDashboard,
    meta: { title: "采购面板", requiresAuth: true, permission: "purchase:list" },
  },
  {
    path: "/procurement/list",
    name: "ProcurementList",
    component: ProcurementList,
    meta: { title: "采购清单", requiresAuth: true, permission: "purchase:list" },
  },
  {
    path: "/procurement/create",
    name: "ProcurementCreate",
    component: ProcurementCreate,
    meta: { title: "创建采购单", requiresAuth: true, permission: "purchase:create" },
  },
  // 维修套包
  {
    path: "/repair-kit",
    name: "RepairKit",
    redirect: "/repair-kit/list",
    meta: { title: "维修套包", requiresAuth: true },
  },
  {
    path: "/repair-kit/list",
    name: "RepairKitList",
    component: RepairKitList,
    meta: { title: "套包列表", requiresAuth: true, permission: "repair_kit:list" },
  },
  {
    path: "/repair-kit/create",
    name: "RepairKitCreate",
    component: RepairKitCreate,
    meta: { title: "创建套包", requiresAuth: true, permission: "repair_kit:create" },
  },
  // 系统工具
  {
    path: "/system/backup",
    name: "DataBackup",
    component: DataBackup,
    meta: { title: "数据备份", requiresAuth: true, permission: "user:list" },
  },
  {
    path: "/system/notification",
    name: "NotificationList",
    component: NotificationList,
    meta: { title: "通知管理", requiresAuth: true, permission: "user:list" },
  },
  // NC同步
  {
    path: "/nc",
    name: "NC",
    redirect: "/nc/sync",
    meta: { title: "NC数据同步", requiresAuth: true },
  },
  {
    path: "/nc/sync",
    name: "NCSync",
    component: NCSync,
    meta: { title: "NC同步管理", requiresAuth: true, permission: "nc:sync" },
  },
  // 系统设置
  {
    path: "/system",
    name: "System",
    redirect: "/system/user",
    meta: { title: "系统设置", requiresAuth: true },
  },
  {
    path: "/system/user",
    name: "UserList",
    component: UserList,
    meta: { title: "用户管理", requiresAuth: true, permission: "user:list" },
  },
  {
    path: "/system/role",
    name: "RoleList",
    component: RoleList,
    meta: { title: "角色管理", requiresAuth: true, permission: "role:list" },
  },
  {
    path: "/system/log",
    name: "OperationLog",
    component: OperationLog,
    meta: { title: "操作日志", requiresAuth: true, permission: "user:list" },
  },
  {
    path: "/system/department",
    name: "SystemDepartment",
    component: DepartmentList,
    meta: { title: "部门管理", requiresAuth: true, permission: "department:list" },
  },
];

// 创建路由实例
const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes: staticRoutes,
});

// 路由守卫
let isRoutesAdded = false;

router.beforeEach(async (to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title
    ? `${to.meta.title} - WMS仓库管理系统`
    : "WMS仓库管理系统";

  // 公开路由直接放行
  if (to.meta.public) {
    return next();
  }

  // 检查登录状态
  const token = localStorage.getItem("wms_token");
  const store = useStore();
  const user = store.user;

  if (!token) {
    return next("/login");
  }

  // 首次加载时添加业务路由
  if (!isRoutesAdded && user) {
    // 将业务路由添加到根路由下
    const rootRoute = router.getRoutes().find((r) => r.path === "/");
    if (rootRoute) {
      businessRoutes.forEach((route) => {
        router.addRoute(rootRoute.name, route);
      });
    }
    isRoutesAdded = true;

    // 跳转到目标路由
    return next({ ...to, replace: true });
  }

  // 权限检查
  const requiredPermission = to.meta.permission;
  if (requiredPermission) {
    const hasPermission = store.hasPermission(requiredPermission);
    if (!hasPermission) {
      return next("/profile");
    }
  }

  next();
});

export default router;
