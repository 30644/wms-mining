<template>
  <el-button
    v-if="hasPermission"
    :type="type"
    :size="size"
    :plain="plain"
    :disabled="disabled"
    :loading="loading"
    :icon="icon"
    @click="handleClick"
  >
    <slot></slot>
  </el-button>
</template>

<script>
import { computed } from "vue";
import { useStore } from "@/stores";

export default {
  name: "PermissionButton",
  props: {
    permission: {
      type: String,
      default: "",
    },
    type: {
      type: String,
      default: "default",
    },
    size: {
      type: String,
      default: "default",
    },
    plain: {
      type: Boolean,
      default: false,
    },
    disabled: {
      type: Boolean,
      default: false,
    },
    loading: {
      type: Boolean,
      default: false,
    },
    icon: {
      type: Object,
      default: null,
    },
  },
  emits: ["click"],
  setup(props, { emit }) {
    const store = useStore();
    const hasPermission = computed(() => {
      const user = store.user;
      const permissions = store.permissions;

      // 超级管理员
      if (user?.role === "super_admin" || user?.is_admin) {
        return true;
      }

      // 无权限要求
      if (!props.permission) {
        return true;
      }

      return permissions.includes(props.permission);
    });

    const handleClick = (e) => {
      if (hasPermission.value) {
        emit("click", e);
      }
    };

    return { hasPermission, handleClick };
  },
};
</script>
