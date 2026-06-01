<template>
  <div class="scrap-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>报损单列表</span>
          <el-button type="primary" @click="handleAdd">新增报损</el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="报损单号">
          <el-input
            v-model="searchForm.order_no"
            placeholder="请输入单号"
            clearable
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option label="待审核" value="pending" />
            <el-option label="已审核" value="approved" />
            <el-option label="已完成" value="completed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="order_no" label="报损单号" width="150" sortable />
        <el-table-column prop="warehouse_name" label="仓库" width="120" sortable />
        <el-table-column prop="total_quantity" label="总数量" width="80" sortable />
        <el-table-column prop="total_amount" label="损失金额" width="100" sortable>
          <template #default="{ row }">¥{{ row.total_amount }}</template>
        </el-table-column>
        <el-table-column prop="reason" label="报损原因" min-width="150" sortable />
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'待审核',value:'pending'},{text:'已审核',value:'approved'},{text:'已完成',value:'completed'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{
              getStatusName(row.status)
            }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="160" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)"
              >查看</el-button
            >
            <el-button
              type="success"
              link
              @click="handleApprove(row)"
              v-if="row.status === 'pending'"
              >审核</el-button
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
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";
import { scrapAPI } from "@/api/services";

export default {
  name: "ScrapList",
  setup() {
    const router = useRouter();
    const loading = ref(false);
    const tableData = ref([]);
    const searchForm = reactive({ order_no: "", status: "" });
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 });
    const getStatusType = (status) =>
      ({ pending: "warning", approved: "success", completed: "primary" }[
        status
      ] || "info");
    const getStatusName = (status) =>
      ({ pending: "待审核", approved: "已审核", completed: "已完成" }[status] ||
      status);
    const loadData = async () => {
      loading.value = true;
      try {
        const res = await scrapAPI.list({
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
      router.push("/scrap/create");
    };
    const handleView = (row) => {
      ElMessage.info("查看报损单功能开发中");
    };
    const handleApprove = async (row) => {
      try {
        await ElMessageBox.confirm("确定审核通过该报损单吗？", "提示", {
          type: "warning",
        });
        await scrapAPI.approve(row.id);
        ElMessage.success("审核成功");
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
