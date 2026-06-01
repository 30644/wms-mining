<template>
  <div class="supplier-evaluation">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>供应商评估</span>
          <el-button type="primary" @click="dialogVisible = true">新建评估</el-button>
        </div>
      </template>

      <el-form :inline="true">
        <el-form-item label="供应商">
          <el-select v-model="filterSupplierId" placeholder="全部" clearable filterable style="width: 200px" @change="loadData">
            <el-option v-for="s in supplierList" :key="s.id" :label="s.supplier_name" :value="s.id" />
          </el-select>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column prop="supplier_name" label="供应商" min-width="150" sortable />
        <el-table-column prop="score" label="综合评分" width="120" sortable>
          <template #default="{ row }">
            <el-tag :type="row.score >= 80 ? 'success' : row.score >= 60 ? 'warning' : 'danger'" size="small">
              {{ row.score }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="quality_score" label="质量" width="80" sortable />
        <el-table-column prop="delivery_score" label="交期" width="80" sortable />
        <el-table-column prop="price_score" label="价格" width="80" sortable />
        <el-table-column prop="service_score" label="服务" width="80" sortable />
        <el-table-column prop="evaluation_period" label="评估周期" width="120" sortable />
        <el-table-column prop="evaluator_name" label="评估人" width="100" sortable />
        <el-table-column prop="created_at" label="评估时间" width="160" sortable />
      </el-table>
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </el-card>

    <!-- 新建评估弹窗 -->
    <el-dialog v-model="dialogVisible" title="新建供应商评估" width="550px">
      <el-form :model="form" label-width="120px">
        <el-form-item label="供应商" required>
          <el-select v-model="form.supplier_id" placeholder="请选择" filterable style="width: 100%">
            <el-option v-for="s in supplierList" :key="s.id" :label="s.supplier_name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="综合评分" required>
          <el-slider v-model="form.score" :min="0" :max="100" show-input style="width: 100%" />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="质量评分">
              <el-slider v-model="form.quality_score" :min="0" :max="100" show-input />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="交期评分">
              <el-slider v-model="form.delivery_score" :min="0" :max="100" show-input />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="价格评分">
              <el-slider v-model="form.price_score" :min="0" :max="100" show-input />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="服务评分">
              <el-slider v-model="form.service_score" :min="0" :max="100" show-input />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="评估周期">
          <el-select v-model="form.evaluation_period" style="width: 100%">
            <el-option label="月度" value="monthly" />
            <el-option label="季度" value="quarterly" />
            <el-option label="年度" value="yearly" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.comment" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { ElMessage } from "element-plus";
import { supplierAPI } from "@/api/services";

export default {
  name: "SupplierEvaluation",
  setup() {
    const loading = ref(false);
    const submitting = ref(false);
    const tableData = ref([]);
    const supplierList = ref([]);
    const filterSupplierId = ref(null);
    const dialogVisible = ref(false);
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 });
    const form = reactive({
      supplier_id: null,
      score: 80,
      quality_score: 80,
      delivery_score: 80,
      price_score: 80,
      service_score: 80,
      evaluation_period: "monthly",
      comment: "",
    });

    const loadSuppliers = async () => {
      try {
        const res = await supplierAPI.list({ page: 1, page_size: 999 });
        supplierList.value = res.data?.list || [];
      } catch (e) { console.error(e); }
    };

    const loadData = async () => {
      loading.value = true;
      try {
        const res = await supplierAPI.getEvaluationList({
          supplier_id: filterSupplierId.value,
          page: pagination.page,
          page_size: pagination.pageSize,
        });
        tableData.value = res.data?.list || [];
        pagination.total = res.data?.total || 0;
      } catch (e) {
        console.error(e);
      } finally {
        loading.value = false;
      }
    };

    const handleSubmit = async () => {
      if (!form.supplier_id) {
        ElMessage.warning("请选择供应商");
        return;
      }
      submitting.value = true;
      try {
        await supplierAPI.createEvaluation({ ...form });
        ElMessage.success("评估提交成功");
        dialogVisible.value = false;
        loadData();
      } catch (e) {
        ElMessage.error(e.message || "提交失败");
      } finally {
        submitting.value = false;
      }
    };

    onMounted(() => {
      loadSuppliers();
      loadData();
    });

    return {
      loading, submitting, tableData, supplierList, filterSupplierId,
      dialogVisible, pagination, form, loadData, handleSubmit,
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
</style>
