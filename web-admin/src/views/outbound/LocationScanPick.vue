<template>
  <div class="scan-pick">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>扫码领料</span>
        </div>
      </template>

      <!-- 物料搜索区 -->
      <div class="scan-input-area">
        <el-input
          v-model="searchKeyword"
          placeholder="扫描或输入物料编码 / 名称"
          size="large"
          clearable
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button type="primary" @click="handleSearch" :loading="searchLoading">查询</el-button>
          </template>
        </el-input>
      </div>

      <!-- 搜索结果：按物料+库位展示 -->
      <div v-if="results.length > 0 && !searchLoading" class="results-section">
        <div v-for="item in results" :key="item.inventory_id" class="result-row">
          <div class="mat-info">
            <div class="mat-name">{{ item.material_name }}</div>
            <div class="mat-meta">
              <span>{{ item.material_code }}</span>
              <span>{{ item.specification || '-' }}</span>
              <span>{{ item.unit }}</span>
            </div>
            <div class="mat-loc">
              <el-tag type="success" size="small">{{ item.warehouse_name }}</el-tag>
              <span style="margin: 0 6px; color: #909399;">|</span>
              <span>库位: <strong>{{ item.location_code }}</strong></span>
            </div>
            <div class="mat-stock">
              可用库存: <strong>{{ item.quantity }}</strong> {{ item.unit }}
            </div>
          </div>
          <el-button
            type="primary"
            size="default"
            @click="openPickDialog(item)"
            :disabled="item.quantity <= 0"
          >
            领用
          </el-button>
        </div>
      </div>

      <el-empty v-if="searched && results.length === 0 && !searchLoading" description="未找到匹配的物料库存" />

      <!-- 领用对话框 -->
      <el-dialog v-model="dialogVisible" title="扫码领用" width="90%" max-width="450px" destroy-on-close>
        <el-form :model="pickForm" label-width="80px">
          <el-form-item label="物料">
            <el-input :model-value="pickForm.material_name" disabled />
          </el-form-item>
          <el-form-item label="库位">
            <el-input :model-value="pickForm.location_code" disabled />
          </el-form-item>
          <el-form-item label="仓库">
            <el-input :model-value="pickForm.warehouse_name" disabled />
          </el-form-item>
          <el-form-item label="当前库存">
            <el-input :model-value="pickForm.max_quantity" disabled>
              <template #append>{{ pickForm.unit }}</template>
            </el-input>
          </el-form-item>
          <el-form-item label="领用数量">
            <el-input-number
              v-model="pickForm.quantity"
              :min="1"
              :max="pickForm.max_quantity"
              style="width:100%"
            />
          </el-form-item>
          <el-form-item label="领用人">
            <el-input v-model="pickForm.recipient_name" placeholder="输入领用人" />
          </el-form-item>
          <el-form-item label="领用部门">
            <el-input v-model="pickForm.recipient_department" placeholder="输入领用部门" />
          </el-form-item>
          <el-form-item label="领用原因">
            <el-input v-model="pickForm.reason" placeholder="可选" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="handleScanPick" :loading="picking">确认领用</el-button>
        </template>
      </el-dialog>

      <!-- 领用成功反馈 -->
      <el-dialog v-model="successVisible" title="领用成功" width="90%" max-width="400px">
        <el-result icon="success" title="领用成功" :sub-title="`出库单号: ${successOrderNo}`">
          <template #extra>
            <el-button type="primary" @click="goToDetail">查看出库单</el-button>
            <el-button @click="resetSearch">继续领料</el-button>
          </template>
        </el-result>
      </el-dialog>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive } from "vue";
import { ElMessage } from "element-plus";
import { Search } from "@element-plus/icons-vue";
import { outboundAPI, inventoryAPI } from "@/api/services";
import { useRouter } from "vue-router";

export default {
  name: "LocationScanPick",
  setup() {
    const router = useRouter();
    const searchLoading = ref(false);
    const picking = ref(false);
    const searchKeyword = ref("");
    const results = ref([]);
    const searched = ref(false);
    const dialogVisible = ref(false);
    const successVisible = ref(false);
    const successOrderNo = ref("");
    let successOrderId = null;

    const pickForm = reactive({
      material_id: null,
      material_name: "",
      location_code: "",
      warehouse_name: "",
      max_quantity: 0,
      unit: "",
      quantity: 1,
      recipient_name: "",
      recipient_department: "",
      reason: "扫码领料",
    });

    const handleSearch = async () => {
      const keyword = searchKeyword.value.trim();
      if (!keyword) {
        ElMessage.warning("请输入物料编码或名称");
        return;
      }
      searchLoading.value = true;
      searched.value = true;
      results.value = [];
      try {
        const res = await inventoryAPI.query({ search: keyword, page_size: 100 });
        const list = res.data?.list || [];
        // 过滤有库存的，按物料去重展示每个库位
        results.value = list
          .filter(item => item.quantity > 0)
          .map(item => ({
            inventory_id: item.id,
            material_id: item.material_id,
            material_name: item.material_name,
            material_code: item.material_code,
            specification: item.specification,
            unit: item.unit || '',
            warehouse_name: item.warehouse_name,
            location_code: item.location_code,
            quantity: item.available_quantity || item.quantity || 0,
          }));
      } catch (e) {
        ElMessage.error(e.message || "查询失败");
      } finally {
        searchLoading.value = false;
      }
    };

    const openPickDialog = (item) => {
      pickForm.material_id = item.material_id;
      pickForm.material_name = item.material_name;
      pickForm.location_code = item.location_code;
      pickForm.warehouse_name = item.warehouse_name;
      pickForm.max_quantity = item.quantity;
      pickForm.unit = item.unit;
      pickForm.quantity = 1;
      dialogVisible.value = true;
    };

    const handleScanPick = async () => {
      if (!pickForm.recipient_name) {
        ElMessage.warning("请输入领用人");
        return;
      }
      if (pickForm.quantity < 1 || pickForm.quantity > pickForm.max_quantity) {
        ElMessage.warning("领用数量无效");
        return;
      }
      picking.value = true;
      try {
        const res = await outboundAPI.scanPick({
          location_code: pickForm.location_code,
          material_id: pickForm.material_id,
          quantity: pickForm.quantity,
          recipient_name: pickForm.recipient_name,
          recipient_department: pickForm.recipient_department,
          reason: pickForm.reason || "扫码领料",
        });
        const data = res.data || res;
        successOrderNo.value = data?.outbound_no || "";
        successOrderId = data?.id || null;
        dialogVisible.value = false;
        successVisible.value = true;
      } catch (e) {
        ElMessage.error(e.message || "领用失败");
      } finally {
        picking.value = false;
      }
    };

    const goToDetail = () => {
      if (successOrderId) {
        router.push(`/outbound/edit/${successOrderId}`);
      }
    };

    const resetSearch = () => {
      successVisible.value = false;
      successOrderNo.value = "";
      successOrderId = null;
    };

    return {
      searchLoading,
      picking,
      searchKeyword,
      results,
      searched,
      dialogVisible,
      successVisible,
      successOrderNo,
      pickForm,
      handleSearch,
      openPickDialog,
      handleScanPick,
      goToDetail,
      resetSearch,
      Search,
    };
  },
};
</script>

<style scoped>
.scan-pick {
  max-width: 700px;
  margin: 0 auto;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
}
.scan-input-area {
  margin-bottom: 16px;
}
.results-section {
  margin-top: 8px;
}
.result-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 14px;
  margin-bottom: 10px;
  transition: all 0.2s;
}
.result-row:hover {
  border-color: #409eff;
}
.mat-name {
  font-weight: 600;
  font-size: 15px;
  margin-bottom: 4px;
}
.mat-meta {
  font-size: 12px;
  color: #909399;
  display: flex;
  gap: 8px;
  margin-bottom: 4px;
}
.mat-loc {
  font-size: 13px;
  color: #606266;
  margin-bottom: 4px;
}
.mat-stock {
  font-size: 13px;
  color: #606266;
}
.mat-stock strong {
  color: #e6a23c;
  font-size: 16px;
}
</style>
