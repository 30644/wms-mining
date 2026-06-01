/**
 * 工具函数
 */

// 格式化日期
export const formatDate = (date, format = "YYYY-MM-DD HH:mm:ss") => {
  if (!date) return "";
  const d = new Date(date);
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  const hour = String(d.getHours()).padStart(2, "0");
  const minute = String(d.getMinutes()).padStart(2, "0");
  const second = String(d.getSeconds()).padStart(2, "0");

  return format
    .replace("YYYY", year)
    .replace("MM", month)
    .replace("DD", day)
    .replace("HH", hour)
    .replace("mm", minute)
    .replace("ss", second);
};

// 格式化金额
export const formatMoney = (amount) => {
  if (amount === null || amount === undefined) return "¥0.00";
  return `¥${Number(amount).toFixed(2)}`;
};

// 防重复提交
let isSubmitting = false;
export const preventRepeatSubmit = (callback) => {
  if (isSubmitting) {
    wx.showToast({ title: "请勿重复提交", icon: "none" });
    return false;
  }
  isSubmitting = true;
  callback().finally(() => {
    setTimeout(() => {
      isSubmitting = false;
    }, 2000);
  });
  return true;
};

// 二次确认
export const showConfirm = (title, content) => {
  return new Promise((resolve) => {
    wx.showModal({
      title,
      content,
      success: (res) => {
        resolve(res.confirm);
      },
    });
  });
};

// 获取用户权限
export const getUserPermissions = () => {
  const user = wx.getStorageSync("wms_user") || {};
  return user.permissions || [];
};

// 检查权限
export const hasPermission = (permission) => {
  const permissions = getUserPermissions();
  const user = wx.getStorageSync("wms_user") || {};
  return permissions.includes(permission) || user.role === "super_admin";
};

// 状态显示
export const getStatusName = (status, type = "request") => {
  const statusMap = {
    request: {
      pending: "待审批",
      pending_team_lead_review: "待班长审核",
      pending_leader_review: "待领导审批",
      approved: "已批准",
      rejected: "已驳回",
      cancelled: "已取消",
      completed: "已完成",
    },
    inbound: {
      draft: "草稿",
      pending: "待审核",
      approved: "已审核",
      completed: "已完成",
      cancelled: "已取消",
    },
    outbound: {
      draft: "草稿",
      pending: "待审核",
      approved: "已审核",
      completed: "已完成",
      cancelled: "已取消",
    },
  };
  return statusMap[type]?.[status] || status;
};

export const getStatusType = (status) => {
  const typeMap = {
    pending: "warning",
    pending_team_lead_review: "warning",
    pending_leader_review: "warning",
    approved: "success",
    rejected: "danger",
    cancelled: "info",
    completed: "success",
    draft: "info",
  };
  return typeMap[status] || "info";
};
