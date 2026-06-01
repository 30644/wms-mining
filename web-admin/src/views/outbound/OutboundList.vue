<template>
  <div class="outbound-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>出库单列表</span>
          <div>
            <el-button
              type="success"
              :disabled="selectedIds.length === 0"
              @click="handleBatchExecute"
            >批量执行出库 ({{ selectedIds.length }})</el-button>
            <el-button type="primary" @click="handleAdd">新增出库</el-button>
          </div>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="出库单号">
          <el-input
            v-model="searchForm.order_no"
            placeholder="请输入单号"
            clearable
          />
        </el-form-item>
        <el-form-item label="出库类型">
          <el-select
            v-model="searchForm.outbound_type"
            placeholder="请选择"
            clearable
            @change="loadData"
            style="width: 150px"
          >
            <el-option label="物资领用" value="requisition" />
            <el-option label="维修出库" value="maintenance" />
            <el-option label="调拨出库" value="transfer_out" />
            <el-option label="盘亏出库" value="inventory_loss" />
            <el-option label="越库领用" value="direct_issue" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable @change="loadData" style="width: 150px">
            <el-option label="草稿" value="draft" />
            <el-option label="待审核" value="pending_approval" />
            <el-option label="已批准" value="approved" />
            <el-option label="已驳回" value="rejected" />
            <el-option label="已出库" value="out_of_stock" />
            <el-option label="已作废" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期范围">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            clearable
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table
        ref="tableRef"
        :data="tableData"
        v-loading="loading"
        border stripe
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="45" />
        <el-table-column type="index" label="序号" width="55" />
        <el-table-column prop="outbound_no" label="出库单号" width="150" sortable />
        <el-table-column prop="outbound_type_name" label="出库类型" width="100" sortable :filters="[{text:'销售出库',value:'销售出库'},{text:'领用出库',value:'领用出库'},{text:'调拨出库',value:'调拨出库'},{text:'退货出库',value:'退货出库'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag size="small">{{ row.outbound_type_name || getTypeName(row.outbound_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="material_name" label="物料名称" min-width="120" sortable>
          <template #default="{ row }">
            {{ row.material_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量" width="70" sortable />
        <el-table-column prop="recipient_name" label="领用人" width="90" sortable>
          <template #default="{ row }">{{ row.recipient_name || '-' }}</template>
        </el-table-column>
        <el-table-column prop="recipient_department" label="领用部门" width="100" sortable>
          <template #default="{ row }">{{ row.recipient_department || '-' }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'草稿',value:'draft'},{text:'待审核',value:'pending_approval'},{text:'已审核',value:'approved'},{text:'已出库',value:'out_of_stock'},{text:'已驳回',value:'rejected'},{text:'已取消',value:'cancelled'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusName(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="creator_name" label="创建人" width="80" sortable>
          <template #default="{ row }">
            {{ row.creator_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160" sortable>
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="approved_at" label="审核时间" width="160" sortable>
          <template #default="{ row }">
            {{ formatTime(row.approved_at) || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button
              type="primary"
              link
              @click="handleSubmitDraft(row)"
              v-if="row.status === 'draft'"
            >提交审核</el-button>
            <el-button
              type="success"
              link
              @click="handleApprove(row)"
              v-if="row.status === 'pending_approval'"
            >审核</el-button>
            <el-button
              type="warning"
              link
              @click="handleExecute(row)"
              v-if="row.status === 'approved'"
            >执行出库</el-button>
            <el-button
              type="danger"
              link
              @click="handleCancel(row)"
              v-if="row.status === 'draft' || row.status === 'pending_approval'"
            >取消</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </el-card>

    <!-- 查看详情对话框 -->
    <el-dialog
      v-model="detailVisible"
      title="出库单详情"
      width="700px"
      :close-on-click-modal="false"
    >
      <template v-if="detailData">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="出库单号">{{ detailData.outbound_no }}</el-descriptions-item>
          <el-descriptions-item label="出库类型">{{ detailData.outbound_type_name || getTypeName(detailData.outbound_type) }}</el-descriptions-item>
          <el-descriptions-item label="物料名称">{{ detailData.material_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="数量">{{ detailData.quantity }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(detailData.status)" size="small">
              {{ getStatusName(detailData.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建人">{{ detailData.creator_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatTime(detailData.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="审核时间">{{ formatTime(detailData.approved_at) || '-' }}</el-descriptions-item>
          <el-descriptions-item label="领用人">{{ detailData.recipient_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="领用部门">{{ detailData.recipient_department || '-' }}</el-descriptions-item>
          <el-descriptions-item label="审核意见" :span="2">{{ detailData.approval_comment || '-' }}</el-descriptions-item>
          <el-descriptions-item label="出库原因" :span="2">{{ detailData.reason || '-' }}</el-descriptions-item>
        </el-descriptions>
        <el-divider content-position="left">出库明细</el-divider>
        <el-table :data="detailData.outbound_items || []" border size="small">
          <el-table-column type="index" label="序号" width="50" />
          <el-table-column prop="material_name" label="物料名称" min-width="120" />
          <el-table-column prop="quantity" label="数量" width="80" />
          <el-table-column prop="location_code" label="库位" width="100" />
          <el-table-column prop="batch_no" label="批次号" width="120" />
        </el-table>
      </template>
    </el-dialog>

    <!-- 审核对话框 -->
    <el-dialog
      v-model="approveVisible"
      title="审核出库单"
      width="450px"
      :close-on-click-modal="false"
    >
      <el-form :model="approveForm" label-width="80px">
        <el-form-item label="审核结果">
          <el-radio-group v-model="approveForm.action">
            <el-radio value="approve">审核通过</el-radio>
            <el-radio value="reject">审核驳回</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="审核意见">
          <el-input
            v-model="approveForm.comment"
            type="textarea"
            :rows="3"
            placeholder="请输入审核意见（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="approveVisible = false">取消</el-button>
        <el-button type="primary" @click="submitApprove" :loading="approveLoading">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { outboundAPI } from "@/api/services";

export default {
  name: "OutboundList",
  setup() {
    const router = useRouter();
    const loading = ref(false);
    const tableData = ref([]);
    const tableRef = ref(null);
    const selectedIds = ref([]);
    const searchForm = reactive({
      order_no: "",
      outbound_type: "",
      status: "",
      dateRange: null,
    });
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 });

    // 详情弹窗
    const detailVisible = ref(false);
    const detailData = ref(null);

    // 审核弹窗
    const approveVisible = ref(false);
    const approveLoading = ref(false);
    const approveForm = reactive({ action: "approve", comment: "" });
    let approveTarget = null;

    const getTypeName = (type) => {
      const map = {
        requisition: "物资领用",
        maintenance: "维修出库",
        transfer_out: "调拨出库",
        inventory_loss: "盘亏出库",
        direct_issue: "越库领用",
      };
      return map[type] || type;
    };
    const getStatusType = (status) => {
      const map = {
        draft: "info",
        pending_approval: "warning",
        approved: "success",
        rejected: "danger",
        out_of_stock: "primary",
        completed: "success",
        cancelled: "info",
      };
      return map[status] || "info";
    };
    const getStatusName = (status) => {
      const map = {
        draft: "草稿",
        pending_approval: "待审核",
        approved: "已批准",
        rejected: "已驳回",
        out_of_stock: "已出库",
        completed: "已完成",
        cancelled: "已作废",
      };
      return map[status] || status;
    };
    const formatTime = (val) => {
      if (!val) return "";
      const d = new Date(val);
      const pad = (n) => String(n).padStart(2, "0");
      return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
    };

    const loadData = async () => {
      loading.value = true;
      try {
        const params = {
          page: pagination.page,
          page_size: pagination.pageSize,
        };
        if (searchForm.order_no) params.order_no = searchForm.order_no;
        if (searchForm.outbound_type) params.outbound_type = searchForm.outbound_type;
        if (searchForm.status) params.status = searchForm.status;
        if (searchForm.dateRange) {
          params.start_date = searchForm.dateRange[0];
          params.end_date = searchForm.dateRange[1];
        }
        const res = await outboundAPI.list(params);
        tableData.value = res.data?.list || [];
        pagination.total = res.data?.total || 0;
      } catch (error) {
        console.error(error);
      } finally {
        loading.value = false;
      }
    };

    const handleAdd = () => {
      router.push("/outbound/create");
    };

    // 查看详情
    const handleView = async (row) => {
      try {
        const res = await outboundAPI.getDetail(row.id);
        detailData.value = res.data;
        detailVisible.value = true;
      } catch (error) {
        ElMessage.error(error.message || "获取详情失败");
      }
    };

    // 提交草稿到审核
    const handleSubmitDraft = async (row) => {
      try {
        await ElMessageBox.confirm(`确认提交出库单 ${row.outbound_no} 到审批中心？`, "提示", {
          type: "warning",
          confirmButtonText: "确认提交",
        });
        await outboundAPI.submit(row.id);
        ElMessage.success("已提交审核");
        loadData();
      } catch (error) {
        if (error !== "cancel") ElMessage.error(error.message || "提交失败");
      }
    };

    // 审核
    const handleApprove = (row) => {
      approveTarget = row;
      approveForm.action = "approve";
      approveForm.comment = "";
      approveVisible.value = true;
    };

    const submitApprove = async () => {
      if (!approveTarget) return;
      approveLoading.value = true;
      try {
        await outboundAPI.approve(approveTarget.id, {
          action: approveForm.action,
          comment: approveForm.comment,
        });
        ElMessage.success(approveForm.action === "approve" ? "审核通过" : "已驳回");
        approveVisible.value = false;
        loadData();
      } catch (error) {
        ElMessage.error(error.message || "审核失败");
      } finally {
        approveLoading.value = false;
      }
    };

    // 单个执行出库（approved → out_of_stock）
    const handleExecute = async (row) => {
      try {
        await ElMessageBox.confirm(`确认执行出库单 ${row.outbound_no} ？`, "提示", {
          type: "warning",
          confirmButtonText: "确认出库",
        });
        await outboundAPI.execute(row.id);
        ElMessage.success("出库成功");
        loadData();
      } catch (error) {
        if (error !== "cancel") ElMessage.error(error.message || "出库失败");
      }
    };

    // 取消（不需要密码）
    const handleCancel = async (row) => {
      try {
        await ElMessageBox.confirm(`确认作废出库单 ${row.outbound_no} ？`, "提示", {
          type: "warning",
          confirmButtonText: "确认作废",
        });
        await outboundAPI.cancel(row.id, { reason: "手动作废" });
        ElMessage.success("已作废");
        loadData();
      } catch (error) {
        if (error !== "cancel") ElMessage.error(error.message || "作废失败");
      }
    };

    // 多选
    const handleSelectionChange = (rows) => {
      selectedIds.value = rows.filter(r => r.status === "approved").map(r => r.id);
    };

    // 批量执行出库
    const handleBatchExecute = async () => {
      if (selectedIds.value.length === 0) {
        ElMessage.warning("请选择已批准状态的出库单");
        return;
      }
      try {
        await ElMessageBox.confirm(
          `确认批量执行 ${selectedIds.value.length} 个出库单？`,
          "提示",
          { type: "warning", confirmButtonText: "批量出库" }
        );
        let successCount = 0;
        for (const id of selectedIds.value) {
          try {
            await outboundAPI.execute(id);
            successCount++;
          } catch (e) {
            console.error(`出库单 ${id} 执行失败:`, e);
          }
        }
        ElMessage.success(`批量出库完成，成功 ${successCount}/${selectedIds.value.length}`);
        loadData();
      } catch (error) {
        if (error !== "cancel") ElMessage.error(error.message || "批量出库失败");
      }
    };

    const handleReset = () => {
      Object.assign(searchForm, {
        order_no: "",
        outbound_type: "",
        status: "",
        dateRange: null,
      });
      loadData();
    };

    onMounted(() => {
      loadData();
    });

    return {
      loading,
      tableData,
      tableRef,
      searchForm,
      pagination,
      selectedIds,
      detailVisible,
      detailData,
      approveVisible,
      approveLoading,
      approveForm,
      getTypeName,
      getStatusType,
      getStatusName,
      formatTime,
      loadData,
      handleAdd,
      handleView,
      handleSubmitDraft,
      handleApprove,
      submitApprove,
      handleExecute,
      handleCancel,
      handleSelectionChange,
      handleBatchExecute,
      handleReset,
    };
  },
};
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.search-form {
  margin-bottom: 20px;
}
.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
