<template>
  <slot v-if="hasPermission" />
  <slot v-else name="fallback"></slot>
</template>

<script>
import { computed } from "vue";
import { useStore } from "@/stores";

export default {
  name: "Permission",
  props: {
    permission: {
      type: String,
      required: true,
    },
    // 是否需要所有权限（默认满足任一即可）
    requireAll: {
      type: Boolean,
      default: false,
    },
  },
  setup(props) {
    const store = useStore();
    const hasPermission = computed(() => {
      const user = store.user;
      const permissions = store.permissions;

      // 超级管理员拥有所有权限
      if (user?.role === "super_admin" || user?.is_admin) {
        return true;
      }

      // 无需权限检查
      if (!props.permission) {
        return true;
      }

      // 检查权限
      if (props.requireAll) {
        const perms = props.permission.split(":");
        return perms.every((p) => permissions.includes(p));
      } else {
        return permissions.includes(props.permission);
      }
    });

    return { hasPermission };
  },
};
</script>
