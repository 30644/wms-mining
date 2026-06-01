<template>
  <div class="excel-operation">
    <el-upload
      v-if="showImport"
      ref="uploadRef"
      :action="importUrl"
      :headers="headers"
      :data="importData"
      :accept="accept"
      :show-file-list="false"
      :before-upload="beforeUpload"
      :on-success="handleSuccess"
      :on-error="handleError"
      :on-progress="handleProgress"
      :disabled="disabled"
      class="import-btn"
    >
      <el-button :size="size" :loading="importing" :disabled="disabled">
        <el-icon><Upload /></el-icon>
        导入
      </el-button>
    </el-upload>

    <el-button
      v-if="showExport"
      :size="size"
      :loading="exporting"
      :disabled="disabled"
      @click="handleExport"
    >
      <el-icon><Download /></el-icon>
      导出
    </el-button>

    <el-button
      v-if="showTemplate"
      :size="size"
      :disabled="disabled"
      @click="handleDownloadTemplate"
    >
      <el-icon><Document /></el-icon>
      模板
    </el-button>
  </div>
</template>

<script>
import { ref } from "vue";
import { ElMessage } from "element-plus";
import { Upload, Download, Document } from "@element-plus/icons-vue";
import axios from "axios";

export default {
  name: "ExcelOperation",
  components: { Upload, Download, Document },
  props: {
    // 导入配置
    showImport: { type: Boolean, default: true },
    importUrl: { type: String, default: "" },
    importData: { type: Object, default: () => ({}) },
    accept: { type: String, default: ".xlsx,.xls" },

    // 导出配置
    showExport: { type: Boolean, default: true },
    exportUrl: { type: String, default: "" },
    exportParams: { type: Object, default: () => ({}) },
    fileName: { type: String, default: "导出数据" },

    // 模板下载
    showTemplate: { type: Boolean, default: false },
    templateUrl: { type: String, default: "" },
    templateName: { type: String, default: "模板.xlsx" },

    // 通用配置
    size: { type: String, default: "default" },
    disabled: { type: Boolean, default: false },
  },
  emits: ["import-success", "import-error", "export-success", "export-error"],
  setup(props, { emit }) {
    const uploadRef = ref(null);
    const importing = ref(false);
    const exporting = ref(false);

    const headers = ref({
      Authorization: `Bearer ${localStorage.getItem("wms_token")}`,
    });

    const beforeUpload = (file) => {
      importing.value = true;
      return true;
    };

    const handleSuccess = (response) => {
      importing.value = false;
      if (response.code === 200) {
        ElMessage.success(response.message || "导入成功");
        emit("import-success", response.data);
      } else {
        ElMessage.error(response.message || "导入失败");
        emit("import-error", response);
      }
    };

    const handleError = (error) => {
      importing.value = false;
      ElMessage.error("导入失败，请检查文件格式");
      emit("import-error", error);
    };

    const handleProgress = () => {
      // 进度处理
    };

    const handleExport = async () => {
      exporting.value = true;
      try {
        const response = await axios.get(props.exportUrl, {
          params: props.exportParams,
          responseType: "blob",
        });

        const blob = new Blob([response.data]);
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = `${props.fileName}.xlsx`;
        link.click();
        window.URL.revokeObjectURL(url);

        ElMessage.success("导出成功");
        emit("export-success");
      } catch (error) {
        ElMessage.error("导出失败");
        emit("export-error", error);
      } finally {
        exporting.value = false;
      }
    };

    const handleDownloadTemplate = async () => {
      if (!props.templateUrl) return;

      try {
        const response = await axios.get(props.templateUrl, {
          responseType: "blob",
        });

        const blob = new Blob([response.data]);
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = props.templateName;
        link.click();
        window.URL.revokeObjectURL(url);

        ElMessage.success("模板下载成功");
      } catch (error) {
        ElMessage.error("模板下载失败");
      }
    };

    return {
      uploadRef,
      importing,
      exporting,
      headers,
      beforeUpload,
      handleSuccess,
      handleError,
      handleProgress,
      handleExport,
      handleDownloadTemplate,
    };
  },
};
</script>

<style scoped>
.excel-operation {
  display: inline-flex;
  gap: 8px;
}

.import-btn {
  display: inline-block;
}
</style>
