<template>
  <el-popconfirm
    :title="title"
    :confirm-button-text="confirmText"
    :cancel-button-text="cancelText"
    :confirm-button-type="confirmType"
    @confirm="handleConfirm"
  >
    <template #reference>
      <el-button
        :type="buttonType"
        :size="size"
        :disabled="disabled"
        :loading="loading"
      >
        <slot></slot>
      </el-button>
    </template>
  </el-popconfirm>
</template>

<script>
export default {
  name: "DangerButton",
  props: {
    title: {
      type: String,
      default: "此操作不可逆，是否继续？",
    },
    confirmText: {
      type: String,
      default: "确定",
    },
    cancelText: {
      type: String,
      default: "取消",
    },
    confirmType: {
      type: String,
      default: "danger",
    },
    buttonType: {
      type: String,
      default: "danger",
    },
    size: {
      type: String,
      default: "default",
    },
    disabled: {
      type: Boolean,
      default: false,
    },
    loading: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["confirm"],
  setup(props, { emit }) {
    const handleConfirm = () => {
      emit("confirm");
    };

    return { handleConfirm };
  },
};
</script>
