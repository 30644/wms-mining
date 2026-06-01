<template>
  <el-dialog
    v-model="visible"
    :title="title"
    :width="width"
    :close-on-click-modal="false"
    @close="handleClose"
    class="form-dialog"
  >
    <el-form
      ref="formRef"
      :model="formData"
      :rules="rules"
      :label-width="labelWidth"
      :label-position="labelPosition"
    >
      <slot></slot>
    </el-form>
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="handleClose">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ confirmText }}
        </el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script>
import { ref, watch } from "vue";

export default {
  name: "FormDialog",
  props: {
    modelValue: {
      type: Boolean,
      default: false,
    },
    title: {
      type: String,
      default: "",
    },
    width: {
      type: String,
      default: "600px",
    },
    formData: {
      type: Object,
      default: () => ({}),
    },
    rules: {
      type: Object,
      default: () => ({}),
    },
    labelWidth: {
      type: String,
      default: "100px",
    },
    labelPosition: {
      type: String,
      default: "right",
    },
    confirmText: {
      type: String,
      default: "确定",
    },
    submitting: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["update:modelValue", "submit", "close"],
  setup(props, { emit }) {
    const visible = ref(props.modelValue);
    const formRef = ref(null);

    watch(
      () => props.modelValue,
      (val) => {
        visible.value = val;
      },
    );

    watch(visible, (val) => {
      emit("update:modelValue", val);
    });

    const handleClose = () => {
      emit("close");
      emit("update:modelValue", false);
    };

    const handleSubmit = async () => {
      if (formRef.value) {
        try {
          await formRef.value.validate();
          emit("submit", props.formData);
        } catch (e) {
          // 验证失败
        }
      } else {
        emit("submit", props.formData);
      }
    };

    const validate = () => {
      return formRef.value?.validate();
    };

    const resetFields = () => {
      formRef.value?.resetFields();
    };

    return {
      visible,
      formRef,
      handleClose,
      handleSubmit,
      validate,
      resetFields,
    };
  },
};
</script>

<style scoped>
.form-dialog :deep(.el-dialog__header) {
  padding: 12px 16px;
  background: #f8fafc;
  border-bottom: 1px solid var(--border-color);
}

.form-dialog :deep(.el-dialog__title) {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}

.form-dialog :deep(.el-dialog__body) {
  padding: 16px;
  max-height: 60vh;
  overflow-y: auto;
}

.form-dialog :deep(.el-dialog__footer) {
  padding: 12px 16px;
  border-top: 1px solid var(--border-color);
}
</style>
