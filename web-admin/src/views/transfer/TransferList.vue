<template>
  <div class="transfer-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>调拨单列表</span>
          <el-button type="primary" @click="handleAdd">新增调拨</el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="调拨单号">
          <el-input
            v-model="searchForm.order_no"
            placeholder="请输入单号"
            clearable
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option label="待审核" value="pending_approval" />
            <el-option label="已审核" value="approved" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="order_no" label="调拨单号" width="150" sortable />
        <el-table-column prop="from_warehouse_name" label="调出仓库" width="120" sortable />
        <el-table-column prop="to_warehouse_name" label="调入仓库" width="120" sortable />
        <el-table-column prop="total_quantity" label="总数量" width="80" sortable />
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'待审核',value:'pending_approval'},{text:'已审核',value:'approved'},{text:'已完成',value:'completed'},{text:'已取消',value:'cancelled'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{
              getStatusName(row.status)
            }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="creator_name" label="创建人" width="80" sortable />
        <el-table-column prop="create_time" label="创建时间" width="160" sortable />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)"
              >查看</el-button
            >
            <el-button
              type="success"
              link
              @click="handleApprove(row)"
              v-if="row.status === 'pending_approval'"
              >审核</el-button
            >
            <el-button
              type="warning"
              link
              @click="handleExecute(row)"
              v-if="row.status === 'approved'"
              >执行</el-button
            >
            <el-button
              type="danger"
              link
              @click="handleCancel(row)"
              v-if="row.status === 'pending_approval'"
              >取消</el-button
            >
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

    <el-dialog v-model="detailVisible" title="调拨单详情" width="650px">
      <el-descriptions :column="2" border v-if="detail">
        <el-descriptions-item label="调拨单号">{{ detail.order_no }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ getStatusName(detail.status) }}</el-descriptions-item>
        <el-descriptions-item label="调出仓库">{{ detail.from_warehouse_name }}</el-descriptions-item>
        <el-descriptions-item label="调入仓库">{{ detail.to_warehouse_name }}</el-descriptions-item>
        <el-descriptions-item label="创建人">{{ detail.creator_name }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ detail.create_time }}</el-descriptions-item>
        <el-descriptions-item label="调拨原因" :span="2">{{ detail.reason || '-' }}</el-descriptions-item>
      </el-descriptions>
      <el-divider>调拨明细</el-divider>
      <el-table :data="detail?.items || []" border size="small">
        <el-table-column prop="material_name" label="物料名称" min-width="130" />
        <el-table-column prop="specification" label="规格" width="100" />
        <el-table-column prop="unit" label="单位" width="60" />
        <el-table-column prop="quantity" label="数量" width="80" align="right" />
      </el-table>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { transferAPI } from "@/api/services";

export default {
  name: "TransferList",
  setup() {
    const router = useRouter();
    const loading = ref(false);
    const tableData = ref([]);
    const searchForm = reactive({ order_no: "", status: "" });
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 });

    const getStatusType = (status) => {
      const map = {
        pending: "warning",
        approved: "success",
        completed: "primary",
        cancelled: "info",
      };
      return map[status] || "info";
    };
    const getStatusName = (status) => {
      const map = {
        pending: "待审核",
        approved: "已审核",
        completed: "已完成",
        cancelled: "已取消",
      };
      return map[status] || status;
    };

    const loadData = async () => {
      loading.value = true;
      try {
        const res = await transferAPI.list({
          ...searchForm,
          page: pagination.page,
          page_size: pagination.pageSize,
        });
        tableData.value = res.data?.list || [];
        pagination.total = res.data?.total || 0;
      } catch (error) {
        console.error(error);
      } finally {
        loading.value = false;
      }
    };

    const handleAdd = () => {
      router.push("/transfer/create");
    };
    const detailVisible = ref(false)
    const detail = ref(null)
    const handleView = async (row) => {
      try {
        const res = await transferAPI.getDetail(row.id)
        detail.value = res.data || res
        detailVisible.value = true
      } catch (e) {
        ElMessage.error('加载详情失败')
      }
    };
    const handleApprove = async (row) => {
      try {
        await ElMessageBox.confirm("确定审核通过该调拨单吗？", "提示", {
          type: "warning",
        });
        await transferAPI.approve(row.id);
        ElMessage.success("审核成功");
        loadData();
      } catch (error) {
        if (error !== "cancel") console.error(error);
      }
    };
    const handleExecute = async (row) => {
      try {
        await ElMessageBox.confirm("确定执行该调拨单吗？", "提示", {
          type: "warning",
        });
        await transferAPI.execute(row.id);
        ElMessage.success("执行成功");
        loadData();
      } catch (error) {
        if (error !== "cancel") console.error(error);
      }
    };
    const handleCancel = async (row) => {
      try {
        await ElMessageBox.confirm("确定取消该调拨单吗？", "提示", {
          type: "warning",
        });
        await transferAPI.cancel(row.id);
        ElMessage.success("取消成功");
        loadData();
      } catch (error) {
        if (error !== "cancel") console.error(error);
      }
    };
    const handleReset = () => {
      Object.assign(searchForm, { order_no: "", status: "" });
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
      getStatusType,
      getStatusName,
      loadData,
      handleAdd,
      handleView,
      handleApprove,
      handleExecute,
      handleCancel,
      handleReset,
      detailVisible,
      detail,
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
