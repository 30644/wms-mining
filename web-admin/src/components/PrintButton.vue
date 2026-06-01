<template>
  <el-button
    v-if="hasPermission"
    :size="size"
    :disabled="disabled"
    @click="handlePrint"
  >
    <el-icon><Printer /></el-icon>
    打印
  </el-button>
</template>

<script>
import { computed } from "vue";
import { ElMessage } from "element-plus";
import { Printer } from "@element-plus/icons-vue";
import { useStore } from "@/stores";

export default {
  name: "PrintButton",
  components: { Printer },
  props: {
    permission: { type: String, default: "" },
    printData: { type: Object, default: () => ({}) },
    template: { type: String, default: "default" },
    size: { type: String, default: "default" },
    disabled: { type: Boolean, default: false },
  },
  emits: ["print"],
  setup(props, { emit }) {
    const store = useStore();
    const hasPermission = computed(() => {
      const user = store.user;
      if (user?.role === "super_admin" || user?.is_admin) return true;
      if (!props.permission) return true;
      return store.permissions.includes(props.permission);
    });

    const handlePrint = () => {
      // 构建打印内容
      const printContent = buildPrintContent(props.printData, props.template);

      // 创建打印窗口
      const printWindow = window.open("", "_blank");
      if (!printWindow) {
        ElMessage.error("无法打开打印窗口，请检查浏览器设置");
        return;
      }

      printWindow.document.write(printContent);
      printWindow.document.close();
      printWindow.print();

      emit("print", props.printData);
    };

    const buildPrintContent = (data, template) => {
      const styles = `
        <style>
          * { margin: 0; padding: 0; box-sizing: border-box; }
          body { font-family: 'Microsoft YaHei', sans-serif; font-size: 12px; padding: 20px; }
          .print-header { text-align: center; margin-bottom: 20px; }
          .print-header h1 { font-size: 18px; margin-bottom: 10px; }
          .print-table { width: 100%; border-collapse: collapse; margin-bottom: 20px; }
          .print-table th, .print-table td { border: 1px solid #333; padding: 8px; text-align: left; }
          .print-table th { background: #f5f5f5; }
          .print-footer { display: flex; justify-content: space-between; margin-top: 20px; }
          .print-footer div { width: 30%; }
          @media print { body { padding: 0; } }
        </style>
      `;

      let content = "";

      if (template === "inbound") {
        content = `
          <div class="print-header">
            <h1>入库单</h1>
            <p>单号：${data.order_no || ""}</p>
          </div>
          <table class="print-table">
            <tr><th>物料编码</th><th>物料名称</th><th>规格</th><th>单位</th><th>数量</th></tr>
            ${(data.items || [])
              .map(
                (item) => `
              <tr>
                <td>${item.material_code || ""}</td>
                <td>${item.material_name || ""}</td>
                <td>${item.specification || ""}</td>
                <td>${item.unit || ""}</td>
                <td>${item.quantity || ""}</td>
              </tr>
            `,
              )
              .join("")}
          </table>
          <div class="print-footer">
            <div>制单人：${data.creator_name || ""}</div>
            <div>审核人：${data.reviewer_name || ""}</div>
            <div>日期：${data.create_time || ""}</div>
          </div>
        `;
      } else if (template === "outbound") {
        content = `
          <div class="print-header">
            <h1>出库单</h1>
            <p>单号：${data.order_no || ""}</p>
          </div>
          <table class="print-table">
            <tr><th>物料编码</th><th>物料名称</th><th>规格</th><th>单位</th><th>数量</th></tr>
            ${(data.items || [])
              .map(
                (item) => `
              <tr>
                <td>${item.material_code || ""}</td>
                <td>${item.material_name || ""}</td>
                <td>${item.specification || ""}</td>
                <td>${item.unit || ""}</td>
                <td>${item.quantity || ""}</td>
              </tr>
            `,
              )
              .join("")}
          </table>
          <div class="print-footer">
            <div>领料人：${data.requester_name || ""}</div>
            <div>发料人：${data.provider_name || ""}</div>
            <div>日期：${data.create_time || ""}</div>
          </div>
        `;
      } else if (template === "label") {
        content = `
          <div class="print-header">
            <h1>物料标签</h1>
          </div>
          <table class="print-table">
            <tr><th>物料编码</th><th>${data.material_code || ""}</th></tr>
            <tr><th>物料名称</th><th>${data.material_name || ""}</th></tr>
            <tr><th>规格型号</th><th>${data.specification || ""}</th></tr>
            <tr><th>单位</th><th>${data.unit || ""}</th></tr>
            <tr><th>批次号</th><th>${data.batch_no || ""}</th></tr>
          </table>
        `;
      } else {
        // 默认模板
        content = `
          <div class="print-header">
            <h1>单据打印</h1>
          </div>
          <pre>${JSON.stringify(data, null, 2)}</pre>
        `;
      }

      return `<!DOCTYPE html><html><head><meta charset="utf-8"><title>打印</title>${styles}</head><body>${content}</body></html>`;
    };

    return { hasPermission, handlePrint };
  },
};
</script>
