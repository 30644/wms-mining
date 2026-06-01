<template>
  <div class="transfer-create">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>{{ isEdit ? "编辑调拨单" : "新增调拨单" }}</span>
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
            <el-form-item label="调出仓库" prop="from_warehouse_id">
              <el-select
                v-model="form.from_warehouse_id"
                placeholder="请选择仓库"
                style="width: 100%"
                @change="handleFromWarehouseChange"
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
            <el-form-item label="调入仓库" prop="to_warehouse_id">
              <el-select
                v-model="form.to_warehouse_id"
                placeholder="请选择仓库"
                style="width: 100%"
                @change="handleToWarehouseChange"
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
            <el-form-item label="调出库位" prop="from_location_id">
              <el-select
                v-model="form.from_location_id"
                placeholder="请选择库位"
                style="width: 100%"
                :disabled="!form.from_warehouse_id"
              >
                <el-option
                  v-for="item in fromLocations"
                  :key="item.id"
                  :label="item.code"
                  :value="item.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="调入库位" prop="to_location_id">
              <el-select
                v-model="form.to_location_id"
                placeholder="请选择库位"
                style="width: 100%"
                :disabled="!form.to_warehouse_id"
              >
                <el-option
                  v-for="item in toLocations"
                  :key="item.id"
                  :label="item.code"
                  :value="item.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="调拨原因" prop="reason">
          <el-input
            v-model="form.reason"
            type="textarea"
            :rows="2"
            placeholder="请输入调拨原因"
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

        <el-divider content-position="left">调拨明细</el-divider>

        <div class="toolbar">
          <el-input v-model="materialSearch" placeholder="搜索物料编码/名称" clearable style="width: 260px" @input="filterMaterialList" :disabled="!form.from_warehouse_id" />
          <el-button type="primary" @click="handleAddRow" :disabled="!form.from_warehouse_id">添加物料</el-button>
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
          <el-table-column label="可用库存" width="100">
            <template #default="{ row }">{{
              getAvailableStock(row.material_id)
            }}</template>
          </el-table-column>
          <el-table-column label="调拨数量" width="120">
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
          <el-table-column label="操作" width="80">
            <template #default="{ $index }">
              <el-button type="danger" link @click="handleRemoveRow($index)"
                >删除</el-button
              >
            </template>
          </el-table-column>
        </el-table>

        <div class="total-info">
          <span>总数量：{{ totalQuantity }}</span>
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
  transferAPI,
  warehouseAPI,
  inventoryAPI,
} from "@/api/services";

export default {
  name: "TransferCreate",
  setup() {
    const router = useRouter();
    const route = useRoute();
    const formRef = ref();
    const isEdit = ref(false);
    const warehouseList = ref([]);
    const fromLocations = ref([]);
    const toLocations = ref([]);
    const materialList = ref([]);
    const filteredMaterialList = ref([]);
    const materialSearch = ref('');
    const inventoryList = ref([]);

    const loadFromLocations = async () => {
      if (!form.from_warehouse_id) { fromLocations.value = []; return; }
      const res = await warehouseAPI.getLocations(form.from_warehouse_id);
      fromLocations.value = res.data?.list || res.data || [];
    };
    const loadToLocations = async () => {
      if (!form.to_warehouse_id) { toLocations.value = []; return; }
      const res = await warehouseAPI.getLocations(form.to_warehouse_id);
      toLocations.value = res.data?.list || res.data || [];
    };

    const form = reactive({
      from_warehouse_id: "",
      to_warehouse_id: "",
      from_location_id: "",
      to_location_id: "",
      reason: "",
      remark: "",
      items: [],
    });
    const rules = {
      from_warehouse_id: [
        { required: true, message: "请选择调出仓库", trigger: "change" },
      ],
      to_warehouse_id: [
        { required: true, message: "请选择调入仓库", trigger: "change" },
      ],
      reason: [{ required: true, message: "请输入调拨原因", trigger: "blur" }],
    };

    const totalQuantity = computed(() =>
      form.items.reduce((sum, item) => sum + (item.quantity || 0), 0),
    );

    const loadWarehouse = async () => {
      const res = await warehouseAPI.list();
      warehouseList.value = res.data?.list || res.data || [];
    };
    const loadInventory = async () => {
      if (!form.from_warehouse_id) { materialList.value = []; return; }
      try {
        const res = await inventoryAPI.query({
          warehouse_id: form.from_warehouse_id,
          page: 1,
          page_size: 200,
        });
        inventoryList.value = res.data?.list || res.data || [];
        materialList.value = inventoryList.value.map((i) => ({
          id: i.material_id,
          material_code: i.material_code,
          material_name: i.material_name,
          specification: i.specification || i.material_spec || '',
          unit: i.unit || i.material_unit || '',
          available_quantity: i.available_quantity || i.quantity || 0,
        }));
        filterMaterialList();
      } catch (e) {
        ElMessage.error('加载库存失败: ' + (e?.message || ''));
        materialList.value = [];
        filteredMaterialList.value = [];
      }
    };
    const filterMaterialList = () => {
      const kw = (materialSearch.value || '').toLowerCase();
      if (!kw) { filteredMaterialList.value = [...materialList.value]; return; }
      filteredMaterialList.value = materialList.value.filter((m) =>
        (m.material_code || '').toLowerCase().includes(kw) ||
        (m.material_name || '').toLowerCase().includes(kw)
      );
    };
    const getAvailableStock = (materialId) => {
      const inv = inventoryList.value.find((i) => i.material_id === materialId);
      return inv?.available_quantity || inv?.quantity || 0;
    };
    const handleFromWarehouseChange = () => {
      form.items = [];
      form.from_location_id = "";
      loadFromLocations();
      loadInventory();
    };
    const handleToWarehouseChange = () => {
      form.to_location_id = "";
      loadToLocations();
    };
    const handleMaterialChange = (index) => {
      const item = form.items[index];
      const material = materialList.value.find(
        (m) => m.id === item.material_id,
      );
      if (material) {
        item.specification = material.specification;
        item.unit = material.unit;
        item.max_qty = material.available_quantity;
      }
    };
    const handleAddRow = () => {
      form.items.push({
        material_id: "",
        specification: "",
        unit: "",
        quantity: 1,
      });
    };
    const handleRemoveRow = (index) => {
      form.items.splice(index, 1);
    };
    const handleBack = () => {
      router.back();
    };

    const checkSameLocation = () => {
      if (form.from_warehouse_id && form.from_warehouse_id === form.to_warehouse_id) {
        if (form.from_location_id && form.from_location_id === form.to_location_id) {
          ElMessage.warning("调出和调入不能是同一仓库的同一库位，请选择不同库位");
          return false;
        }
        ElMessage.info("同仓库不同库位调拨");
      }
      return true;
    };
    watch([() => form.from_location_id, () => form.to_location_id], () => {
      if (form.from_location_id && form.to_location_id) checkSameLocation();
    });
    const handleSave = async () => {
      try {
        await formRef.value.validate();
        if (!checkSameLocation()) return;
        if (form.items.length === 0) {
          ElMessage.warning("请添加调拨明细");
          return;
        }
        await transferAPI.create(form);
        ElMessage.success("保存成功");
        router.push("/transfer");
      } catch (error) {
        if (error !== "cancel") console.error(error);
      }
    };
    const handleSubmit = async () => {
      try {
        await formRef.value.validate();
        if (!checkSameLocation()) return;
        if (form.items.length === 0) {
          ElMessage.warning("请添加调拨明细");
          return;
        }
        await transferAPI.createAndSubmit(form);
        ElMessage.success("提交成功");
        router.push("/transfer");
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
      fromLocations,
      toLocations,
      handleToWarehouseChange,
      filteredMaterialList,
      materialSearch,
      filterMaterialList,
      totalQuantity,
      getAvailableStock,
      handleFromWarehouseChange,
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
</style>
