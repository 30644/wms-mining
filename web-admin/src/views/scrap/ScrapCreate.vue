<template>
  <div class="scrap-create">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>{{ isEdit ? "编辑报损单" : "新增报损单" }}</span>
          <div>
            <el-button @click="handleBack">返回</el-button>
            <el-button type="primary" @click="handleSave">保存</el-button>
            <el-button type="success" @click="handleSubmit">提交审核</el-button>
          </div>
        </div>
      </template>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="仓库" prop="warehouse_id">
              <el-select
                v-model="form.warehouse_id"
                placeholder="请选择仓库"
                style="width: 100%"
                @change="handleWarehouseChange"
              >
                <el-option
                  v-for="item in warehouseList"
                  :key="item.id"
                  :label="item.warehouse_name"
                  :value="item.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="报损日期" prop="scrap_date">
              <el-date-picker
                v-model="form.scrap_date"
                type="date"
                placeholder="请选择日期"
                style="width: 100%"
                value-format="YYYY-MM-DD"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="报损原因" prop="reason">
          <el-input
            v-model="form.reason"
            type="textarea"
            :rows="2"
            placeholder="请输入报损原因"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="form.remark"
            type="textarea"
            :rows="2"
            placeholder="请输入备注"
          />
        </el-form-item>

        <el-divider content-position="left">报损明细</el-divider>

        <div class="toolbar">
          <el-input v-model="materialSearch" placeholder="搜索物料编码/名称" clearable style="width: 260px" @input="filterMaterialList" :disabled="!form.warehouse_id" />
          <el-button type="primary" @click="handleAddRow" :disabled="!form.warehouse_id">添加物料</el-button>
        </div>
        <el-table :data="form.items" border stripe>
          <el-table-column type="index" label="序号" width="60" />
          <el-table-column label="物料" min-width="200">
            <template #default="{ row, $index }">
              <el-select
                v-model="row.material_id"
                placeholder="请选择物料"
                style="width: 100%"
                filterable
                @change="handleMaterialChange($index)"
              >
                <el-option
                  v-for="item in filteredMaterialList"
                  :key="item.id"
                  :label="`${item.material_code} - ${item.material_name}`"
                  :value="item.id"
                />
              </el-select>
            </template>
          </el-table-column>
          <el-table-column prop="specification" label="规格型号" width="120" />
          <el-table-column prop="unit" label="单位" width="80" />
          <el-table-column label="库存数量" width="100"
            ><template #default="{ row }">{{
              getAvailableStock(row.material_id)
            }}</template></el-table-column
          >
          <el-table-column label="报损数量" width="120">
            <template #default="{ row }">
              <el-input-number
                v-model="row.quantity"
                :min="1"
                :max="Math.max(1, getAvailableStock(row.material_id))"
                :step="1"
                controls-position="right"
                style="width: 100%"
              />
            </template>
          </el-table-column>
          <el-table-column label="单价" width="120">
            <template #default="{ row }">
              <el-input-number
                v-model="row.unit_price"
                :min="0"
                :precision="2"
                controls-position="right"
                style="width: 100%"
              />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="80"
            ><template #default="{ $index }"
              ><el-button type="danger" link @click="handleRemoveRow($index)"
                >删除</el-button
              ></template
            ></el-table-column
          >
        </el-table>

        <div class="total-info">
          <span>总数量：{{ totalQuantity }}</span
          ><span>损失金额：¥{{ totalAmount }}</span>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, watch } from "vue";
import { useRouter, useRoute } from "vue-router";
import { ElMessage } from "element-plus";
import {
  scrapAPI,
  warehouseAPI,
  inventoryAPI,
} from "@/api/services";

export default {
  name: "ScrapCreate",
  setup() {
    const router = useRouter();
    const route = useRoute();
    const formRef = ref();
    const isEdit = ref(false);
    const warehouseList = ref([]);
    const materialList = ref([]);
    const inventoryList = ref([]);

    const form = reactive({
      warehouse_id: "",
      scrap_date: new Date().toISOString().split("T")[0],
      reason: "",
      remark: "",
      items: [],
    });
    const rules = {
      warehouse_id: [
        { required: true, message: "请选择仓库", trigger: "change" },
      ],
      scrap_date: [
        { required: true, message: "请选择报损日期", trigger: "change" },
      ],
      reason: [{ required: true, message: "请输入报损原因", trigger: "blur" }],
    };

    const totalQuantity = computed(() =>
      form.items.reduce((sum, item) => sum + (item.quantity || 0), 0),
    );
    const totalAmount = computed(() =>
      form.items
        .reduce(
          (sum, item) => sum + (item.quantity || 0) * (item.unit_price || 0),
          0,
        )
        .toFixed(2),
    );

    const loadWarehouse = async () => {
      const res = await warehouseAPI.list();
      warehouseList.value = res.data?.list || res.data || [];
    };
    const materialSearch = ref('')
    const filteredMaterialList = ref([])
    const loadInventory = async () => {
      if (!form.warehouse_id) { materialList.value = []; filteredMaterialList.value = []; return; }
      try {
        const res = await inventoryAPI.query({ warehouse_id: form.warehouse_id, page: 1, page_size: 200 });
        const data = res?.data || res;
        const list = data?.list || [];
        inventoryList.value = list;
        materialList.value = list.map((i) => ({
          id: i.material_id,
          material_code: i.material_code,
          material_name: i.material_name,
          specification: i.specification || i.material_spec || '',
          unit: i.unit || i.material_unit || '',
          available_quantity: i.available_quantity || i.quantity || 0,
        }));
        filterMaterialList();
      } catch (e) {
        console.error('加载库存失败', e);
        materialList.value = []; filteredMaterialList.value = [];
      }
    };
    const filterMaterialList = () => {
      const kw = (materialSearch.value || '').toLowerCase();
      filteredMaterialList.value = kw ? materialList.value.filter(m =>
        (m.material_code||'').toLowerCase().includes(kw) || (m.material_name||'').toLowerCase().includes(kw)
      ) : [...materialList.value];
    };
    const getAvailableStock = (materialId) => {
      const inv = inventoryList.value.find((i) => i.material_id === materialId);
      return inv?.available_quantity || inv?.quantity || 0;
    };
    const handleWarehouseChange = () => {
      form.items = [];
      loadInventory();
    };
    watch(() => form.warehouse_id, () => {
      if (form.warehouse_id) loadInventory();
    });
    const handleMaterialChange = (index) => {
      const item = form.items[index];
      const material = materialList.value.find(m => m.id === item.material_id);
      if (material) { item.specification = material.specification; item.unit = material.unit; }
    };
    const handleAddRow = () => {
      form.items.push({
        material_id: "",
        specification: "",
        unit: "",
        quantity: 1,
        unit_price: 0,
      });
    };
    const handleRemoveRow = (index) => {
      form.items.splice(index, 1);
    };
    const handleBack = () => {
      router.back();
    };

    const handleSave = async () => {
      try {
        await formRef.value.validate();
        if (form.items.length === 0) {
          ElMessage.warning("请添加报损明细");
          return;
        }
        await scrapAPI.create(form);
        ElMessage.success("保存成功");
        router.push("/scrap");
      } catch (error) {
        if (error !== "cancel") console.error(error);
      }
    };
    const handleSubmit = async () => {
      try {
        await formRef.value.validate();
        if (form.items.length === 0) {
          ElMessage.warning("请添加报损明细");
          return;
        }
        await scrapAPI.createAndSubmit(form);
        ElMessage.success("提交成功");
        router.push("/scrap");
      } catch (error) {
        if (error !== "cancel") console.error(error);
      }
    };

    onMounted(() => {
      loadWarehouse();
      if (route.query.id) {
        isEdit.value = true;
      }
    });
    return {
      formRef,
      isEdit,
      form,
      rules,
      warehouseList,
      filteredMaterialList,
      materialSearch,
      filterMaterialList,
      totalQuantity,
      totalAmount,
      getAvailableStock,
      handleWarehouseChange,
      handleMaterialChange,
      handleAddRow,
      handleRemoveRow,
      handleBack,
      handleSave,
      handleSubmit,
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
.toolbar {
  margin-bottom: 15px;
}
.total-info {
  margin-top: 20px;
  text-align: right;
  font-size: 16px;
  font-weight: 600;
}
.total-info span {
  margin-left: 30px;
}
</style>
