<template>
  <div class="inbound-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>到货入库</span>
          <el-button type="primary" @click="$router.push('/inbound/create')">新增入库单</el-button>
        </div>
      </template>
      <!-- 扫码执行入库 -->
      <div class="scan-execute-bar">
        <el-input
          v-model="scanOrderNo"
          placeholder="扫描入库单号，审核通过的单据将直接进入执行入库"
          size="large"
          clearable
          @keyup.enter="handleScanOrderNo"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button @click="handleScanOrderNo" :loading="scanOrderLoading">执行入库</el-button>
          </template>
        </el-input>
      </div>
      <!-- 快捷筛选Tab -->
      <div class="filter-tabs">
        <el-radio-group v-model="filterTab" size="small" @change="handleTabChange">
          <el-radio-button value="">全部</el-radio-button>
          <el-radio-button value="approved">待入库</el-radio-button>
          <el-radio-button value="pending_inbound_review">待入库审核</el-radio-button>
          <el-radio-button value="completed">已入库</el-radio-button>
        </el-radio-group>
      </div>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="入库单号">
          <el-input
            v-model="searchForm.order_no"
            placeholder="请输入单号"
            clearable
          />
        </el-form-item>
        <el-form-item label="入库类型">
          <el-select
            v-model="searchForm.inbound_type"
            placeholder="请选择"
            clearable
            @change="loadData"
            style="width: 150px"
          >
            <el-option label="采购入库" value="procurement" />
            <el-option label="调拨入库" value="transfer_in" />
            <el-option label="退库入库" value="return" />
            <el-option label="盘盈入库" value="inventory_gain" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable @change="loadData" style="width: 150px">
            <el-option label="到货登记" value="draft" />
            <el-option label="待审核" value="pending_review" />
            <el-option label="审核通过" value="approved" />
            <el-option label="待入库审核" value="pending_inbound_review" />
            <el-option label="已入库" value="completed" />
            <el-option label="审核驳回" value="rejected" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <!-- 批量操作工具栏 -->
      <div class="batch-bar" v-if="selectedRows.length > 0">
        <el-alert :title="`已选择 ${selectedRows.length} 项`" type="info" :closable="false" show-icon style="flex:1">
          <template #title>
            <span>已选择 <b>{{ selectedRows.length }}</b> 项</span>
            <el-button type="primary" link size="small" @click="clearSelection" style="margin-left:8px">清除选择</el-button>
          </template>
        </el-alert>
        <div class="batch-actions">
          <el-button type="success" @click="handleBatchApprove" :disabled="!canBatchApprove">
            批量入库通过
          </el-button>
          <el-button type="danger" @click="handleBatchReject" :disabled="!canBatchReject">
            批量入库驳回
          </el-button>
          <el-button type="primary" @click="handleBatchSubmit" :disabled="!canBatchSubmit">
            批量提交审核
          </el-button>
          <el-button type="warning" @click="handleBatchCancel" :disabled="!canBatchCancel">
            批量取消
          </el-button>
        </div>
      </div>
      <CrudTable
        ref="multipleTableRef"
        :data="tableData"
        :loading="loading"
        :total="pagination.total"
        :page="pagination.page"
        :page-size="pagination.pageSize"
        show-selection
        show-index
        :page-sizes="[10, 20, 50]"
        @update:page="pagination.page = $event; loadData()"
        @update:page-size="pagination.pageSize = $event; loadData()"
        @selection-change="handleSelectionChange"
      >
        <el-table-column prop="inbound_no" label="入库单号" width="160" show-overflow-tooltip sortable />
        <el-table-column prop="inbound_type" label="入库类型" width="90" align="center" sortable :filters="[{text:'采购入库',value:'procurement'},{text:'调拨入库',value:'transfer_in'},{text:'退库入库',value:'return'},{text:'盘盈入库',value:'inventory_gain'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag size="small" effect="plain">{{ getTypeName(row.inbound_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="material_name" label="物料名称" min-width="140" show-overflow-tooltip sortable />
        <el-table-column prop="supplier" label="供应商" min-width="120" show-overflow-tooltip sortable />
        <el-table-column prop="quantity" label="数量" width="70" align="right" sortable />
        <el-table-column label="直领出库" width="140" sortable prop="outbound_order_no">
          <template #default="{ row }">
            <template v-if="row.outbound_order_no">
              <el-tag size="small" type="primary" effect="plain">
                {{ row.outbound_order_no }}
              </el-tag>
            </template>
            <span v-else style="color: #c0c4cc; font-size: 12px;">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="105" align="center" sortable :filters="[{text:'到货登记',value:'draft'},{text:'待审核',value:'pending_review'},{text:'审核通过',value:'approved'},{text:'待入库审核',value:'pending_inbound_review'},{text:'已入库',value:'completed'},{text:'审核驳回',value:'rejected'},{text:'已取消',value:'cancelled'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small" effect="plain" round>
              {{ row.status === 'completed' && row.direct_issue_quantity && row.quantity && Number(row.direct_issue_quantity) >= Number(row.quantity) ? '全部直领' : getStatusName(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="operator_name" label="创建人" width="75" align="center" sortable />
        <el-table-column prop="created_at" label="创建时间" width="155" sortable />
        <el-table-column label="操作" width="175" fixed="right" align="center">
          <template #default="{ row }">
            <div class="action-btns">
              <el-button type="primary" link size="small" @click="handleView(row)">查看</el-button>
              <span class="action-divider" v-if="row.status === 'draft'"></span>
              <el-button
                type="primary" link size="small"
                @click="handleSubmit(row)"
                v-if="row.status === 'draft'"
              >提交审核</el-button>
              <span class="action-divider" v-if="row.status === 'approved' || row.status === 'pending_inbound_review'"></span>
              <el-button
                type="warning" link size="small"
                @click="handleExecute(row)"
                v-if="row.status === 'approved'"
              >执行入库</el-button>
              <el-button
                type="primary" link size="small"
                @click="handleInboundReview(row)"
                v-if="row.status === 'pending_inbound_review'"
              >入库审核</el-button>
              <span class="action-divider" v-if="row.status === 'draft' || row.status === 'pending_review'"></span>
              <el-button
                type="danger" link size="small"
                @click="handleCancel(row)"
                v-if="row.status === 'draft' || row.status === 'pending_review'"
              >取消</el-button>
              <PrintButton
                v-if="row.status === 'completed'"
                template="label"
                :printData="{
                  material_code: row.material_code,
                  material_name: row.material_name,
                  specification: row.specification,
                  unit: row.unit,
                  batch_no: row.batch_info,
                }"
                size="small"
              />
            </div>
          </template>
        </el-table-column>
      </CrudTable>
    </el-card>

    <!-- 查看详情弹窗 -->
    <el-dialog v-model="detailVisible" title="入库单详情" width="800px">
      <div v-if="detailRow">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="入库单号" :span="2">{{ detailRow.inbound_no }}</el-descriptions-item>
          <el-descriptions-item label="入库类型">{{ getTypeName(detailRow.inbound_type) }}</el-descriptions-item>
          <el-descriptions-item label="物料名称">{{ detailRow.material_name }}</el-descriptions-item>
          <el-descriptions-item label="规格型号">{{ detailRow.specification_text || '-' }}</el-descriptions-item>
          <el-descriptions-item label="数量">{{ detailRow.quantity }}</el-descriptions-item>
          <el-descriptions-item label="单位">{{ detailRow.unit_text || '-' }}</el-descriptions-item>
          <el-descriptions-item label="供应商">{{ detailRow.supplier || '-' }}</el-descriptions-item>
          <el-descriptions-item label="批次信息">{{ detailRow.batch_info || '-' }}</el-descriptions-item>
          <el-descriptions-item label="当前库位">{{ detailRow.location_code || '未指定' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(detailRow.status)" size="small">{{ getStatusName(detailRow.status) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建人">{{ detailRow.operator_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ detailRow.created_at || '-' }}</el-descriptions-item>
          <el-descriptions-item label="采购单号" :span="2">{{ detailRow.procurement_order_no || '-' }}</el-descriptions-item>
          <el-descriptions-item label="到货确认人" :span="2">{{ detailRow.arrival_confirmer_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="到货确认时间" :span="2">{{ detailRow.arrival_confirmed_at || '-' }}</el-descriptions-item>
        </el-descriptions>
        <el-divider content-position="left">验收记录</el-divider>
        <el-descriptions :column="2" border size="small" v-if="detailRow.procurement_reviewer_id">
          <el-descriptions-item label="验收人" :span="2">{{ detailRow.procurement_reviewer_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="验收时间" :span="2">{{ detailRow.procurement_reviewed_at || '-' }}</el-descriptions-item>
          <el-descriptions-item label="验收意见" :span="2">{{ detailRow.procurement_comment || '无' }}</el-descriptions-item>
        </el-descriptions>
        <el-empty v-else-if="detailRow.status !== 'draft'" description="暂无验收记录" :image-size="60" />
        <el-divider content-position="left">入库审核</el-divider>
        <el-descriptions :column="2" border size="small" v-if="detailRow.inbound_reviewer_id">
          <el-descriptions-item label="入库审核人" :span="2">{{ detailRow.inbound_reviewer_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="审核时间" :span="2">{{ detailRow.inbound_reviewed_at || '-' }}</el-descriptions-item>
          <el-descriptions-item label="审核意见" :span="2">{{ detailRow.inbound_review_comment || '无' }}</el-descriptions-item>
        </el-descriptions>
        <el-empty v-else-if="detailRow.status === 'pending_inbound_review'" description="等待入库审核" :image-size="60" />
        <el-divider content-position="left">越库/直接领用</el-divider>
        <div v-if="detailRow.direct_issue_quantity">
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="越库数量">{{ detailRow.direct_issue_quantity }}</el-descriptions-item>
            <el-descriptions-item label="领用人/部门">{{ detailRow.direct_issue_recipient || '-' }}</el-descriptions-item>
            <el-descriptions-item label="关联出库单号" :span="2">{{ detailRow.outbound_order_no || '-' }}</el-descriptions-item>
          </el-descriptions>
        </div>
        <el-empty v-else description="无越库领用" :image-size="60" />
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 执行入库弹窗（支持部分越库） -->
    <el-dialog v-model="executeVisible" title="执行入库" width="580px">
      <div v-if="executeRow" class="execute-dialog">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="入库单号" :span="2">{{ executeRow.inbound_no }}</el-descriptions-item>
          <el-descriptions-item label="物料名称">{{ executeRow.material_name }}</el-descriptions-item>
          <el-descriptions-item label="总数量">{{ executeRow.quantity }}</el-descriptions-item>
          <el-descriptions-item label="供应商">{{ executeRow.supplier || '-' }}</el-descriptions-item>
          <el-descriptions-item label="当前库位">{{ executeRow.location_code || '未指定' }}</el-descriptions-item>
        </el-descriptions>
        <el-divider>数量分配</el-divider>
        <el-form style="margin-top: 16px" label-width="120px">
          <el-form-item label="入库数量" required>
            <el-input-number
              v-model="storageQty"
              :min="0"
              :max="executeRow.quantity"
              :precision="2"
              style="width: 100%"
              @change="onStorageQtyChange"
            />
            <div class="form-hint">实际上架数量，将进入库存（总数量 - 越库数量）</div>
          </el-form-item>
          <el-form-item label="越库领用数量">
            <el-input-number
              v-model="directIssueQty"
              :min="0"
              :max="executeRow.quantity"
              :precision="2"
              style="width: 100%"
              @change="onDirectIssueQtyChange"
            />
            <div class="form-hint">不进入库存，直接发往领用部门</div>
          </el-form-item>
          <el-form-item label="领用人/部门" v-if="directIssueQty > 0" required>
            <el-input v-model="directIssueRecipient" placeholder="请输入领用人或部门名称" />
          </el-form-item>
          <el-form-item label="选择库位" required>
            <el-select v-model="executeLocationId" placeholder="请选择入库库位" filterable style="width: 100%">
              <el-option
                v-for="item in allLocations"
                :key="item.id"
                :label="`${item.code} (${item.warehouse_name || item.warehouse_id})`"
                :value="item.id"
              />
            </el-select>
          </el-form-item>
        </el-form>
        <el-alert
          v-if="directIssueQty > 0 && storageQty > 0"
          title="部分越库：入库部分将进入待入库审核，越库部分将生成出库记录"
          type="info"
          show-icon
          :closable="false"
          style="margin-top: 12px"
        />
        <el-alert
          v-else-if="directIssueQty > 0 && storageQty === 0"
          title="全部越库：物料不进入库存，直接完成并生成出库记录"
          type="warning"
          show-icon
          :closable="false"
          style="margin-top: 12px"
        />
        <el-alert
          v-else
          title="全部入库：将进入待入库审核，审核后更新库存"
          type="info"
          show-icon
          :closable="false"
          style="margin-top: 12px"
        />
      </div>
      <template #footer>
        <el-button @click="executeVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmExecute" :loading="executeLoading">确认执行</el-button>
      </template>
    </el-dialog>

    <!-- 入库审核弹窗 -->
    <el-dialog v-model="reviewVisible" title="入库审核" width="500px">
      <div v-if="reviewRow" class="review-dialog">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="入库单号" :span="2">{{ reviewRow.inbound_no }}</el-descriptions-item>
          <el-descriptions-item label="物料名称">{{ reviewRow.material_name }}</el-descriptions-item>
          <el-descriptions-item label="数量">{{ reviewRow.quantity }}</el-descriptions-item>
          <el-descriptions-item label="当前库位">{{ reviewRow.location_code || '未指定' }}</el-descriptions-item>
          <el-descriptions-item label="供应商">{{ reviewRow.supplier || '-' }}</el-descriptions-item>
        </el-descriptions>
        <div style="margin-top: 16px; display: flex; gap: 12px; justify-content: center;">
          <el-button type="danger" size="large" @click="reviewReject" :loading="reviewLoading" style="flex: 1">
            驳回
          </el-button>
          <el-button type="success" size="large" @click="reviewApprove" :loading="reviewLoading" style="flex: 1">
            审核通过
          </el-button>
        </div>
        <el-input
          v-model="reviewComment"
          type="textarea"
          placeholder="审核意见（可选）"
          :rows="2"
          style="margin-top: 12px"
        />
      </div>
      <template #footer>
        <el-button @click="reviewVisible = false">取消</el-button>
      </template>
    </el-dialog>

    <!-- 直接领用已合并到执行入库弹窗中，支持部分越库和全部越库 -->


  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { Search } from "@element-plus/icons-vue";
import { inboundAPI, warehouseAPI } from "@/api/services";
import { usePasswordConfirm } from "@/utils/usePasswordConfirm";
import PrintButton from "@/components/PrintButton.vue";
import CrudTable from "@/components/CrudTable.vue";

export default {
  name: "InboundList",
  components: { PrintButton, CrudTable },
  setup() {
    const loading = ref(false);
    const tableData = ref([]);
    const searchForm = reactive({ order_no: "", inbound_type: "", status: "" });
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 });
    const multipleTableRef = ref(null);
    const selectedRows = ref([]);

    const handleSelectionChange = (rows) => {
      selectedRows.value = rows;
    };

    const clearSelection = () => {
      if (multipleTableRef.value?.clearSelection) {
        multipleTableRef.value.clearSelection();
      }
      selectedRows.value = [];
    };

    // 批量操作判断
    const canBatchApprove = computed(() => selectedRows.value.length > 0 && selectedRows.value.every(r => r.status === 'pending_inbound_review'));
    const canBatchReject = computed(() => selectedRows.value.length > 0 && selectedRows.value.every(r => r.status === 'pending_inbound_review'));
    const canBatchSubmit = computed(() => selectedRows.value.length > 0 && selectedRows.value.every(r => r.status === 'draft'));
    const canBatchCancel = computed(() => selectedRows.value.length > 0 && selectedRows.value.every(r => ['draft', 'pending_review'].includes(r.status)));

    const handleBatchSubmit = async () => {
      if (!canBatchSubmit) return;
      try {
        await ElMessageBox.confirm(`确定批量提交 ${selectedRows.value.length} 个到货单审核？`, '提示', { type: 'warning' });
        let success = 0, fail = 0;
        for (const row of selectedRows.value) {
          try {
            await inboundAPI.submit(row.id);
            success++;
          } catch (e) {
            fail++;
          }
        }
        ElMessage.success(`提交完成：成功 ${success}，失败 ${fail}`);
        clearSelection();
        loadData();
      } catch (e) { /* cancelled */ }
    };

    const handleBatchCancel = async () => {
      if (!canBatchCancel) return;
      try {
        await ElMessageBox.confirm(`确定批量取消 ${selectedRows.value.length} 个入库单？`, '提示', { type: 'warning' });
        let success = 0, fail = 0;
        for (const row of selectedRows.value) {
          try {
            await inboundAPI.cancel(row.id, { reason: '批量取消' });
            success++;
          } catch (e) {
            fail++;
          }
        }
        ElMessage.success(`取消完成：成功 ${success}，失败 ${fail}`);
        clearSelection();
        loadData();
      } catch (e) { /* cancelled */ }
    };

    const handleBatchApprove = async () => {
      if (!canBatchApprove) return;
      try {
        await ElMessageBox.confirm(`确定批量通过 ${selectedRows.value.length} 个入库单的入库审核？`, '提示', { type: 'warning' });
        let success = 0, fail = 0;
        for (const row of selectedRows.value) {
          try {
            await inboundAPI.inboundReview(row.id, { action: 'approve', comment: '批量审核通过' });
            success++;
          } catch (e) {
            fail++;
          }
        }
        ElMessage.success(`审核完成：成功 ${success}，失败 ${fail}`);
        clearSelection();
        loadData();
      } catch (e) { /* cancelled */ }
    };

    const handleBatchReject = async () => {
      if (!canBatchReject) return;
      try {
        await ElMessageBox.confirm(`确定批量驳回 ${selectedRows.value.length} 个入库单的入库审核？`, '提示', { type: 'warning' });
        let success = 0, fail = 0;
        for (const row of selectedRows.value) {
          try {
            await inboundAPI.inboundReview(row.id, { action: 'reject', comment: '批量驳回' });
            success++;
          } catch (e) {
            fail++;
          }
        }
        ElMessage.success(`驳回完成：成功 ${success}，失败 ${fail}`);
        clearSelection();
        loadData();
      } catch (e) { /* cancelled */ }
    };

    // 快捷筛选Tab
    const filterTab = ref("");

    const handleTabChange = (val) => {
      searchForm.status = val;
      pagination.page = 1;
      loadData();
    };

    // 扫码执行入库
    const scanOrderNo = ref("");
    const scanOrderLoading = ref(false);

    const handleScanOrderNo = async () => {
      const no = scanOrderNo.value.trim();
      if (!no) return;
      scanOrderLoading.value = true;
      try {
        const res = await inboundAPI.list({ order_no: no, page: 1, page_size: 10 });
        const list = res.data?.list || [];
        if (list.length === 0) {
          ElMessage.warning(`未找到入库单: ${no}`);
          return;
        }
        const order = list[0];
        if (order.status === "approved") {
          // 直接打开执行入库弹窗
          executeRow.value = order;
          executeLocationId.value = order.location_id || null;
          executeVisible.value = true;
          await loadAllLocations();
          scanOrderNo.value = "";
        } else if (order.status === "completed") {
          ElMessage.info("该入库单已完成入库");
        } else if (order.status === "draft") {
          ElMessage.info("该入库单尚未提交审核");
        } else if (order.status === "pending_review") {
          ElMessage.info("该入库单正在审核中");
        } else {
          ElMessage.info(`当前状态: ${getStatusName(order.status)}，无法执行入库`);
        }
      } catch (e) {
        ElMessage.error("查询入库单失败");
      } finally {
        scanOrderLoading.value = false;
      }
    };

    const getTypeName = (type) => {
      const map = {
        procurement: "采购入库",
        transfer_in: "调拨入库",
        return: "退库入库",
        inventory_gain: "盘盈入库",
      };
      return map[type] || type;
    };
    const getStatusType = (status) => {
      const map = {
        draft: "info",
        pending_review: "warning",
        approved: "success",
        pending_inbound_review: "warning",
        completed: "primary",
        rejected: "danger",
        cancelled: "info",
      };
      return map[status] || "info";
    };
    const getStatusName = (status) => {
      const map = {
        draft: "到货登记",
        pending_review: "待审核",
        approved: "审核通过",
        pending_inbound_review: "待入库审核",
        completed: "已入库",
        rejected: "审核驳回",
        cancelled: "已取消",
      };
      return map[status] || status;
    };

    const loadData = async () => {
      loading.value = true;
      try {
        const params = { page: pagination.page, page_size: pagination.pageSize };
        for (const key of Object.keys(searchForm)) {
          if (searchForm[key] || searchForm[key] === 0) params[key] = searchForm[key];
        }
        const res = await inboundAPI.list(params);
        tableData.value = res.data?.list || [];
        pagination.total = res.data?.total || 0;
      } catch (error) {
        console.error(error);
      } finally {
        loading.value = false;
      }
    };

    // 查看详情
    // 查看详情
    const detailVisible = ref(false);
    const detailRow = ref(null);

    const handleView = (row) => {
      detailRow.value = row;
      detailVisible.value = true;
    };
    const handleSubmit = async (row) => {
      try {
        await ElMessageBox.confirm("确定提交该到货单审核吗？", "提示", {
          type: "warning",
        });
        await inboundAPI.submit(row.id);
        ElMessage.success("提交审核成功");
        loadData();
      } catch (error) {
        if (error === "cancel") return;
        const msg = error?.response?.data?.detail || error?.response?.data?.message || error.message || "提交审核失败";
        ElMessage.error(msg);
        console.error(error);
      }
    };
    // 执行入库弹窗（支持部分越库）
    const executeVisible = ref(false);
    const executeRow = ref(null);
    const executeLocationId = ref(null);
    const executeLoading = ref(false);
    const allLocations = ref([]);
    const storageQty = ref(0);
    const directIssueQty = ref(0);
    const directIssueRecipient = ref("");

    const loadAllLocations = async () => {
      try {
        const res = await warehouseAPI.getAllLocations();
        allLocations.value = res.data?.list || res.data || [];
      } catch (e) {
        console.error(e);
        allLocations.value = [];
      }
    };

    const handleExecute = async (row) => {
      executeRow.value = row;
      executeLocationId.value = row.location_id || null;
      // 默认全部入库
      storageQty.value = row.quantity || 0;
      directIssueQty.value = 0;
      directIssueRecipient.value = row.direct_issue_recipient || "";
      executeVisible.value = true;
      await loadAllLocations();
    };

    const onStorageQtyChange = (val) => {
      const total = executeRow.value?.quantity || 0;
      directIssueQty.value = Math.max(0, total - (val || 0));
    };

    const onDirectIssueQtyChange = (val) => {
      const total = executeRow.value?.quantity || 0;
      storageQty.value = Math.max(0, total - (val || 0));
    };

    const confirmExecute = async () => {
      if (!executeLocationId.value) {
        ElMessage.warning("请选择入库库位");
        return;
      }
      if (storageQty.value === 0 && directIssueQty.value === 0) {
        ElMessage.warning("入库数量和越库数量不能同时为0");
        return;
      }
      if (directIssueQty.value > 0 && !directIssueRecipient.value) {
        ElMessage.warning("越库领用必须指定领用人/部门");
        return;
      }
      executeLoading.value = true;
      try {
        await inboundAPI.execute(executeRow.value.id, {
          location_id: executeLocationId.value,
          direct_issue_quantity: directIssueQty.value > 0 ? directIssueQty.value : undefined,
          direct_issue_recipient: directIssueQty.value > 0 ? directIssueRecipient.value : undefined,
          comment: "",
        });
        ElMessage.success("执行成功");
        executeVisible.value = false;
        loadData();
      } catch (error) {
        ElMessage.error(error.message || "执行失败");
      } finally {
        executeLoading.value = false;
      }
    };
    const { confirmWithPassword } = usePasswordConfirm();
    const handleCancel = async (row) => {
      try {
        const confirmed = await confirmWithPassword("将作废入库单");
        if (!confirmed) return;
        await inboundAPI.cancel(row.id, { reason: "手动取消" });
        ElMessage.success("取消成功");
        loadData();
      } catch (error) {
        if (error !== "cancel") console.error(error);
      }
    };
    // 入库审核
    const reviewVisible = ref(false);
    const reviewRow = ref(null);
    const reviewComment = ref("");
    const reviewLoading = ref(false);

    const handleInboundReview = (row) => {
      reviewRow.value = row;
      reviewComment.value = "";
      reviewVisible.value = true;
    };

    const reviewApprove = async () => {
      if (!reviewRow.value) return;
      reviewLoading.value = true;
      try {
        await inboundAPI.inboundReview(reviewRow.value.id, {
          action: "approve",
          comment: reviewComment.value || "",
        });
        ElMessage.success("入库审核通过，库存已更新");
        reviewVisible.value = false;
        loadData();
      } catch (error) {
        ElMessage.error(error.message || "审核失败");
      } finally {
        reviewLoading.value = false;
      }
    };

    const reviewReject = async () => {
      if (!reviewRow.value) return;
      reviewLoading.value = true;
      try {
        await inboundAPI.inboundReview(reviewRow.value.id, {
          action: "reject",
          comment: reviewComment.value || "",
        });
        ElMessage.success("已驳回入库审核");
        reviewVisible.value = false;
        loadData();
      } catch (error) {
        ElMessage.error(error.message || "驳回失败");
      } finally {
        reviewLoading.value = false;
      }
    };

    const handleReset = () => {
      Object.assign(searchForm, { order_no: "", inbound_type: "", status: "" });
      loadData();
    };

    onMounted(() => {
      loadData();
    });
    return {
      loading,
      tableData,
      searchForm,
      pagination,
      Search,
      getTypeName,
      getStatusType,
      getStatusName,
      loadData,
      multipleTableRef,
      selectedRows,
      handleSelectionChange,
      clearSelection,
      canBatchApprove, canBatchReject, canBatchSubmit, canBatchCancel,
      handleBatchApprove, handleBatchReject, handleBatchSubmit, handleBatchCancel,
      handleView,
      detailVisible,
      detailRow,
      handleSubmit,
      executeVisible,
      executeRow,
      executeLocationId,
      executeLoading,
      allLocations,
      handleExecute,
      confirmExecute,
      storageQty, directIssueQty, directIssueRecipient,
      onStorageQtyChange, onDirectIssueQtyChange,
      handleCancel,
      reviewVisible, reviewRow, reviewComment, reviewLoading,
      handleInboundReview, reviewApprove, reviewReject,
      handleReset,
      filterTab,
      handleTabChange,
      scanOrderNo,
      scanOrderLoading,
      handleScanOrderNo,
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
.scan-execute-bar {
  margin-bottom: 12px;
}
.scan-execute-bar .el-input {
  max-width: 500px;
}
.form-hint {
  font-size: 12px;
  color: #909399;
  line-height: 1.4;
  margin-top: 4px;
}
.batch-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.batch-bar .el-alert {
  margin-bottom: 0;
}
.batch-actions {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}
</style>
