// 权限指令
import { useStore } from "@/stores";

export default {
  mounted(el, binding) {
    const { value } = binding;
    const store = useStore();
    const permissions = store.permissions;
    const user = store.user;

    // 超级管理员拥有所有权限
    if (user?.role === "super_admin" || user?.is_admin) {
      return;
    }

    // 无权限要求
    if (!value) {
      return;
    }

    // 检查权限
    const hasPermission = permissions.includes(value);

    if (!hasPermission) {
      el.parentNode && el.parentNode.removeChild(el);
    }
  },
};
