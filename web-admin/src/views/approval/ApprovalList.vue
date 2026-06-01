<template>
  <div class="approval-container">
    <el-card class="filter-card">
      <el-form :inline="true" :model="queryForm" class="filter-form">
        <el-form-item label="审批类型">
          <el-radio-group v-model="queryForm.type" @change="handleQuery">
            <el-radio-button value="">全部</el-radio-button>
            <el-radio-button value="inbound">入库</el-radio-button>
            <el-radio-button value="material_request">领料</el-radio-button>
            <el-radio-button value="transfer">调拨</el-radio-button>
            <el-radio-button value="scrap">报废</el-radio-button>
            <el-radio-button value="return">退货</el-radio-button>
            <el-radio-button value="purchase">采购</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="审批状态">
          <el-radio-group v-model="queryForm.status" @change="handleQuery">
            <el-radio-button value="">全部</el-radio-button>
            <el-radio-button value="pending">待审批</el-radio-button>
            <el-radio-button value="approved">已通过</el-radio-button>
            <el-radio-button value="rejected">已拒绝</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="申请日期">
          <el-date-picker
            v-model="queryForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleQuery">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
        <el-form-item style="margin-left: auto;">
          <el-button :icon="sortOrder === 'asc' ? 'SortUp' : 'SortDown'" @click="toggleSort" text>
            日期{{ sortOrder === 'asc' ? '↑' : '↓' }}
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card">
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="type" label="审批类型" width="120" sortable :filters="[{text:'入库审批',value:'inbound'},{text:'出库审批',value:'outbound'},{text:'领用申请',value:'request'},{text:'报损审批',value:'scrap'},{text:'调拨审批',value:'transfer'},{text:'退货审批',value:'return'},{text:'采购审批',value:'purchase'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getTypeTagType(row.type)">{{
              getTypeName(row.type)
            }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="business_no" label="业务单号" width="150" sortable />
        <el-table-column
          prop="title"
          label="申请标题"
          min-width="160"
          show-overflow-tooltip
          sortable
        />
        <el-table-column prop="material_name" label="物料名称" width="130" sortable />
        <el-table-column prop="specification_text" label="规格型号" width="120" sortable />
        <el-table-column prop="quantity" label="数量" width="70" sortable />
        <el-table-column prop="applicant_name" label="申请人" width="100" sortable />
        <el-table-column prop="created_at" label="申请日期" width="160" sortable>
          <template #default="{ row }">
            <span style="font-size: 13px;">{{ row.created_at ? row.created_at.slice(0, 16).replace('T', ' ') : (row.apply_date || '-') }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="审批状态" width="100" sortable :filters="[{text:'待审批',value:'pending'},{text:'已通过',value:'approved'},{text:'已驳回',value:'rejected'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getStatusTagType(row.status)">{{
              getStatusName(row.status)
            }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="current_approver" label="当前审批人" width="100" sortable />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)"
              >详情</el-button
            >
            <el-button
              v-if="row.status === 'pending' || row.status === 'pending_team_leader' || row.status === 'pending_dept_leader'"
              type="success"
              link
              @click="handleApprove(row)"
              >通过</el-button
            >
            <el-button
              v-if="row.status === 'pending' || row.status === 'pending_team_leader' || row.status === 'pending_dept_leader'"
              type="danger"
              link
              @click="handleReject(row)"
              >拒绝</el-button
            >
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 审批详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="审批详情" width="700px">
      <el-descriptions :column="2" border v-if="currentRow">
        <el-descriptions-item label="业务单号">{{
          currentRow.business_no
        }}</el-descriptions-item>
        <el-descriptions-item label="审批类型">{{
          getTypeName(currentRow.type)
        }}</el-descriptions-item>
        <el-descriptions-item label="物料名称">{{
          currentRow.material_name || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="规格型号">{{
          currentRow.specification_text || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="数量">{{
          currentRow.quantity || "-"
        }}</el-descriptions-item>
        <el-descriptions-item label="申请标题" :span="2">{{
          currentRow.title
        }}</el-descriptions-item>
        <el-descriptions-item label="申请人">{{
          currentRow.applicant_name
        }}</el-descriptions-item>
        <el-descriptions-item label="申请日期">{{
          currentRow.apply_date
        }}</el-descriptions-item>
        <el-descriptions-item label="申请原因" :span="2">{{
          currentRow.reason || "无"
        }}</el-descriptions-item>
        <template v-if="currentRow.direct_issue_quantity">
          <el-descriptions-item label="直领数量">{{
            currentRow.direct_issue_quantity
          }}</el-descriptions-item>
          <el-descriptions-item label="关联出库单">{{
            currentRow.outbound_order_no || "-"
          }}</el-descriptions-item>
        </template>
      </el-descriptions>

      <el-divider content-position="left">审批流程</el-divider>
      <el-timeline>
        <el-timeline-item
          v-for="(item, index) in approvalHistory"
          :key="index"
          :timestamp="item.timestamp"
          :type="item.type"
        >
          <p>
            <strong>{{ item.name }}</strong> {{ item.action }}
          </p>
          <p v-if="item.comment">审批意见：{{ item.comment }}</p>
          <!-- 越库出库记录 -->
          <div v-if="item.extra" style="margin-top: 8px; padding: 8px; background: #f5f7fa; border-radius: 4px;">
            <p style="margin: 2px 0; font-size: 13px;">
              出库单号：<el-tag size="small" type="primary">{{ item.extra.outbound_no }}</el-tag>
            </p>
            <p style="margin: 2px 0; font-size: 13px;" v-if="item.extra.direct_issue_quantity">
              数量：{{ item.extra.direct_issue_quantity }}
            </p>
            <p style="margin: 2px 0; font-size: 13px;" v-if="item.extra.direct_issue_recipient">
              领用部门：{{ item.extra.direct_issue_recipient }}
            </p>
          </div>
        </el-timeline-item>
      </el-timeline>

      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button
          v-if="currentRow && (currentRow.status === 'pending' || currentRow.status === 'pending_team_leader' || currentRow.status === 'pending_dept_leader')"
          type="success"
          @click="handleApprove(currentRow)"
          >通过</el-button
        >
        <el-button
          v-if="currentRow && (currentRow.status === 'pending' || currentRow.status === 'pending_team_leader' || currentRow.status === 'pending_dept_leader')"
          type="danger"
          @click="handleReject(currentRow)"
          >拒绝</el-button
        >
      </template>
    </el-dialog>

    <!-- 审批对话框 -->
    <el-dialog v-model="approvalDialogVisible" title="审批操作" width="500px">
      <el-form
        :model="approvalForm"
        :rules="approvalRules"
        ref="approvalFormRef"
        label-width="100px"
      >
        <el-form-item label="审批意见" prop="comment">
          <el-input
            v-model="approvalForm.comment"
            type="textarea"
            :rows="4"
            placeholder="审批意见（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="approvalDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitApproval">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { approvalAPI, requestAPI } from "@/api/services";
import { useStore } from "@/stores";

const loading = ref(false);
const tableData = ref([]);
const detailDialogVisible = ref(false);
const approvalDialogVisible = ref(false);
const currentRow = ref(null);
const approvalHistory = ref([]);
const approvalFormRef = ref(null);

const queryForm = reactive({
  type: "",
  status: "",
  dateRange: [],
});

const pagination = reactive({
  page: 1,
  size: 20,
  total: 0,
});

const approvalForm = reactive({
  comment: "",
  action: "approve",
});

const approvalRules = {};

const sortOrder = ref("desc");

const toggleSort = () => {
  sortOrder.value = sortOrder.value === "asc" ? "desc" : "asc";
  fetchData();
};

const getTypeName = (type) => {
  const typeMap = {
    inbound: "入库审批",
    outbound: "出库审批",
    transfer: "调拨审批",
    scrap: "报废审批",
    return: "退货审批",
    material_request: "领料审批",
    purchase: "采购审批",
  };
  return typeMap[type] || type;
};

const getTypeTagType = (type) => {
  const typeMap = {
    inbound: "success",
    outbound: "warning",
    transfer: "info",
    scrap: "danger",
    return: "success",
    material_request: "warning",
    purchase: "primary",
  };
  return typeMap[type] || "";
};

const getStatusName = (status) => {
  const statusMap = {
    pending: "待审批",
    pending_review: "待审核",
    pending_team_leader: "待班长审批",
    pending_dept_leader: "待部门审批",
    approved: "已通过",
    rejected: "已拒绝",
  };
  return statusMap[status] || status;
};

const getStatusTagType = (status) => {
  const statusMap = {
    pending: "warning",
    pending_review: "warning",
    pending_team_leader: "warning",
    pending_dept_leader: "warning",
    approved: "success",
    rejected: "danger",
  };
  return statusMap[status] || "";
};

const hasPermission = (permission) => {
  const store = useStore();
  if (store.user?.role === "super_admin" || store.user?.is_admin) return true;
  // 审批中心用 approval:approve 权限
  const permMap = { approve: "approval:approve", reject: "approval:reject" };
  return store.hasPermission(permMap[permission] || permission);
};

const handleQuery = () => {
  pagination.page = 1;
  fetchData();
};

const handleReset = () => {
  queryForm.type = "";
  queryForm.status = "";
  queryForm.dateRange = [];
  handleQuery();
};

const fetchData = async () => {
  loading.value = true;
  try {
    let list = [];
    let total = 0;

    if (queryForm.type === "material_request") {
      // 领料审批走 requestAPI
      const store = useStore()
      const dept = store.user?.department || undefined
      const dateParams = {}
      if (queryForm.dateRange?.[0]) dateParams.start_date = queryForm.dateRange[0];
      if (queryForm.dateRange?.[1]) dateParams.end_date = queryForm.dateRange[1];

      const fetchByStatus = async (s) => {
        const res = await requestAPI.list({
          page: pagination.page,
          page_size: pagination.size,
          status: s,
          department: dept,
          ...dateParams,
        });
        return (res.data.list || []).map((item) => ({
          id: item.id,
          type: "material_request",
          business_no: item.order_no,
          title: `领料申请 - ${item.material_name || ""}`,
          applicant_name: item.requester_name,
          apply_date: item.created_at ? item.created_at.slice(0, 10) : "",
          created_at: item.created_at || "",
          reason: item.use_purpose,
          status: item.status,
        }));
      };

      if (queryForm.status === "pending") {
        list = await fetchByStatus("pending_team_leader");
        list = list.concat(await fetchByStatus("pending_dept_leader"));
        total = list.length;
      } else if (queryForm.status === "approved") {
        const res = await requestAPI.list({
          page: pagination.page,
          page_size: pagination.size,
          status: "pending_warehouse_outbound",
          department: dept,
          ...dateParams,
        });
        list = (res.data.list || []).map((item) => ({ ...item, type: "material_request", status: "approved" }));
        total = res.data.total || 0;
      } else if (queryForm.status === "rejected") {
        const res = await requestAPI.list({
          page: pagination.page,
          page_size: pagination.size,
          status: "leader_rejected",
          department: dept,
          ...dateParams,
        });
        list = (res.data.list || []).map((item) => ({ ...item, type: "material_request", status: "rejected" }));
        total = res.data.total || 0;
      } else {
        list = await fetchByStatus("pending_team_leader");
        list = list.concat(await fetchByStatus("pending_dept_leader"));
        total = list.length;
      }
    } else if (queryForm.type) {
      // 指定了其他类型（inbound/transfer/scrap/return），走审批中心通用接口
      const params = {
        page: pagination.page,
        size: pagination.size,
        ...queryForm,
        start_date: queryForm.dateRange?.[0],
        end_date: queryForm.dateRange?.[1],
        sort_order: sortOrder.value,
      };
      delete params.dateRange;
      const res = await approvalAPI.getList(params);
      list = res.data.list || [];
      total = res.data.total || 0;
    } else {
      // 全部类型：领料 + 通用审批中心
      const fetchRequests = async () => {
        const res = await requestAPI.list({ page: 1, page_size: 999, status: 'pending_team_leader' });
        return (res.data.list || []).map((item) => ({
          id: item.id, type: "material_request",
          business_no: item.order_no,
          title: `领料申请 - ${item.material_name || ""}`,
          applicant_name: item.requester_name,
          apply_date: item.created_at ? item.created_at.slice(0, 10) : "",
          created_at: item.created_at || "",
          reason: item.use_purpose,
          status: item.status,
        }));
      };
      const [reqs, appr] = await Promise.all([
        fetchRequests(),
        approvalAPI.getList({ page: 1, size: 100, sort_order: sortOrder.value }),
      ]);
      list = [...reqs, ...(appr.data.list || [])];
      // 合并后按时间排序
      const reverse = sortOrder.value !== 'asc';
      list.sort((a, b) => {
        const ta = a.created_at || a.apply_date || '';
        const tb = b.created_at || b.apply_date || '';
        return reverse ? tb.localeCompare(ta) : ta.localeCompare(tb);
      });
      total = list.length;
    }

    tableData.value = list;
    pagination.total = total;
  } catch (error) {
    ElMessage.error("获取审批列表失败");
  } finally {
    loading.value = false;
  }
};

const handleDetail = async (row) => {
  currentRow.value = row;
  detailDialogVisible.value = true;
  // 获取审批历史
  try {
    if (row.type === "material_request") {
      approvalHistory.value = [];
    } else {
      const res = await approvalAPI.getHistory(row.id);
      approvalHistory.value = res.data || [];
    }
  } catch (error) {
    approvalHistory.value = [];
  }
};

const handleApprove = (row) => {
  currentRow.value = row;
  approvalForm.action = "approve";
  approvalForm.comment = "";
  approvalDialogVisible.value = true;
};

const handleReject = (row) => {
  currentRow.value = row;
  approvalForm.action = "reject";
  approvalForm.comment = "";
  approvalDialogVisible.value = true;
};

const submitApproval = async () => {
  if (!approvalFormRef.value) return;

  await approvalFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        const action = approvalForm.action === "approve" ? "approve" : "reject";

        if (currentRow.value.type === "material_request") {
          if (currentRow.value.status === "pending_team_leader") {
            // 班长审批
            if (action === "approve") {
              await requestAPI.teamLeaderApprove(currentRow.value.id, { comment: approvalForm.comment });
            } else {
              await requestAPI.teamLeaderReject(currentRow.value.id, { comment: approvalForm.comment });
            }
          } else {
            // 部门领导审批
            if (action === "approve") {
              await requestAPI.approve(currentRow.value.id, { comment: approvalForm.comment });
            } else {
              await requestAPI.reject(currentRow.value.id, { comment: approvalForm.comment });
            }
          }
        } else {
          const res = await approvalAPI.approve({
            id: currentRow.value.id,
            action,
            comment: approvalForm.comment,
          });
          // 审核通过且有越库出库时，显示详细信息
          if (action === "approve" && res.data?.outbound_order_no) {
            const d = res.data;
            ElMessage.success({
              dangerouslyUseHTMLString: true,
              message: `审批通过<br>越库出库单：${d.outbound_order_no}，数量：${d.direct_issue_quantity || 0}`,
              duration: 6000,
            });
            approvalDialogVisible.value = false;
            detailDialogVisible.value = false;
            fetchData();
            return;
          }
        }

        ElMessage.success(action === "approve" ? "审批通过" : "审批拒绝");
        approvalDialogVisible.value = false;
        detailDialogVisible.value = false;
        fetchData();
      } catch (error) {
        ElMessage.error("审批操作失败");
      }
    }
  });
};

const handleSizeChange = (size) => {
  pagination.size = size;
  fetchData();
};

const handleCurrentChange = (page) => {
  pagination.page = page;
  fetchData();
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.approval-container {
  padding: 20px;
}

.filter-card {
  margin-bottom: 20px;
}

.filter-form {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.table-card {
  min-height: 500px;
}
</style>
