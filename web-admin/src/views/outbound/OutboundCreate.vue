<template>
  <div class="outbound-create">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>
            {{ isEdit ? "编辑出库单" : "新增出库单" }}
            <el-tag v-if="emergency" type="danger" size="small" style="margin-left: 8px;">紧急领料 - 事后审批</el-tag>
          </span>
          <div>
            <el-switch
              v-model="emergency"
              active-text="紧急领料"
              inactive-text="正常流程"
              :active-value="true"
              :inactive-value="false"
              style="margin-right: 16px;"
            />
            <el-button @click="handleBack">返回</el-button>
            <el-button v-if="!emergency" type="primary" @click="handleSave" :loading="saving">保存草稿</el-button>
            <el-button v-if="!emergency" type="success" @click="handleSubmit" :loading="submitting">提交审核</el-button>
            <el-button v-if="emergency" type="danger" @click="handleEmergencySubmit" :loading="submitting">确认出库（事后审批）</el-button>
          </div>
        </div>
      </template>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="出库类型" prop="outbound_type">
              <el-select v-model="form.outbound_type" placeholder="请选择出库类型" style="width: 100%">
                <el-option label="领用出库" value="requisition" />
                <el-option label="维修出库" value="maintenance" />
                <el-option label="调拨出库" value="transfer_out" />
                <el-option label="盘亏出库" value="inventory_loss" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12" v-if="form.outbound_type === 'transfer_out'">
            <el-form-item label="目的库房" prop="destination_warehouse_id">
              <el-select v-model="form.destination_warehouse_id" placeholder="请选择目的库房" style="width: 100%">
                <el-option v-for="item in warehouseList" :key="item.id" :label="item.warehouse_name || item.name" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="出库日期" prop="outbound_date">
              <el-date-picker v-model="form.outbound_date" type="date" placeholder="请选择日期" style="width: 100%" value-format="YYYY-MM-DD" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="领用人" prop="recipient_name">
              <el-input v-model="form.recipient_name" placeholder="领用人姓名" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="领用部门" prop="recipient_department">
              <el-input v-model="form.recipient_department" placeholder="领用部门" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="备注">
              <el-input v-model="form.remark" type="textarea" :rows="1" placeholder="出库原因/备注" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-divider content-position="left">出库物料明细</el-divider>

        <div class="toolbar">
          <span class="toolbar-tip">输入关键词后按 <b>Enter</b> 搜索物料，支持名称/编码模糊匹配</span>
        </div>
        <el-table :data="form.items" border stripe>
          <el-table-column type="index" label="序号" width="55" />
          <el-table-column label="物料" min-width="220">
            <template #default="{ row, $index }">
              <el-select
                v-model="row.material_id"
                placeholder="输入关键词后按回车搜索"
                style="width: 100%"
                filterable
                remote
                :remote-method="(q) => handleQueryInput(q, $index)"
                :loading="row._searching"
                @keyup.enter.native="handleSearchEnter($index)"
                @change="(v) => handleMaterialChange($index, v)"
                @visible-change="(v) => handleVisibleChange(v, $index)"
                clearable
                popper-class="material-select-popper"
              >
                <el-option
                  v-for="item in (materialOptions[$index] || materialList)"
                  :key="item.id"
                  :label="`${item.material_code} - ${item.material_name || item.name}`"
                  :value="item.id"
                >
                  <div class="material-option">
                    <span class="mat-code">{{ item.material_code }}</span>
                    <span class="mat-name">{{ item.material_name || item.name }}</span>
                    <span class="mat-spec" v-if="item.specification">/ {{ item.specification }}</span>
                    <span style="flex:1"></span>
                    <span class="mat-stock" :class="{ 'mat-no-stock': (item.inventory_count || 0) === 0 }">
                      库存: {{ item.inventory_count || 0 }}
                    </span>
                  </div>
                </el-option>
                <template #empty>
                  <span v-if="row._searching">搜索中...</span>
                  <span v-else>输入关键词后按 <b>Enter</b> 搜索</span>
                </template>
              </el-select>
            </template>
          </el-table-column>
          <el-table-column label="编码" width="100">
            <template #default="{ row }">
              {{ row.material_code || '-' }}
            </template>
          </el-table-column>
          <el-table-column label="规格" width="90">
            <template #default="{ row }">
              {{ row.specification || '-' }}
            </template>
          </el-table-column>
          <el-table-column label="单位" width="55">
            <template #default="{ row }">
              {{ row.unit || '-' }}
            </template>
          </el-table-column>
          <el-table-column label="仓库" width="140">
            <template #default="{ row, $index }">
              <el-select
                v-model="row._warehouse_id"
                placeholder="请选择仓库"
                style="width: 100%"
                :disabled="!row.material_id || !row._stockWarehouses || row._stockWarehouses.length === 0"
                @change="(v) => handleWarehouseChange($index, v)"
              >
                <el-option
                  v-for="wh in row._stockWarehouses"
                  :key="wh.warehouse_id"
                  :label="`${wh.warehouse_name} (${wh.total_quantity})`"
                  :value="wh.warehouse_id"
                >
                  <span>{{ wh.warehouse_name }}</span>
                  <span style="float:right;color:#909399;font-size:12px">库存: {{ wh.total_quantity }}</span>
                </el-option>
                <template #empty>
                  <span v-if="row._loadingStock">加载中...</span>
                  <span v-else>该物料无可用库存</span>
                </template>
              </el-select>
            </template>
          </el-table-column>
          <el-table-column label="库位" width="120">
            <template #default="{ row, $index }">
              <el-select
                v-model="row.location_id"
                placeholder="库位"
                style="width: 100%"
                :disabled="!row._warehouseLocations || row._warehouseLocations.length === 0"
                @change="() => handleLocationChange($index)"
              >
                <el-option
                  v-for="loc in row._warehouseLocations"
                  :key="loc.location_id"
                  :label="`${loc.location_code} (${loc.quantity})`"
                  :value="loc.location_id"
                >
                  <span>{{ loc.location_code }}</span>
                  <span style="float:right;color:#909399;font-size:12px">库存: {{ loc.quantity }}</span>
                </el-option>
                <template #empty>
                  <span v-if="row._loadingLocations">加载中...</span>
                  <span v-else>该仓库无可用库存</span>
                </template>
              </el-select>
            </template>
          </el-table-column>
          <el-table-column label="出库数量" width="100">
            <template #default="{ row }">
              <el-input-number
                v-model="row.quantity"
                :min="1"
                :max="Math.max(row._maxQuantity || 999, 1)"
                :step="1"
                controls-position="right"
                style="width: 100%"
                :disabled="!row.material_id"
              />
            </template>
          </el-table-column>
          <el-table-column label="批次号" width="100">
            <template #default="{ row }">
              <el-input v-model="row.batch_no" placeholder="可选" :disabled="!row.material_id" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="55" fixed="right">
            <template #default="{ $index }">
              <el-button type="danger" link @click="handleRemoveRow($index)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="table-footer">
          <el-button type="primary" plain @click="handleAddRow" :icon="Plus">添加物料</el-button>
          <span class="total-info">
            已选 <b>{{ form.items.length }}</b> 项，总数量 <b>{{ totalQuantity }}</b>
          </span>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from "vue"
import { useRouter, useRoute } from "vue-router"
import { ElMessage } from "element-plus"
import { Plus } from "@element-plus/icons-vue"
import { outboundAPI, warehouseAPI, materialAPI, inventoryAPI } from "@/api/services"

export default {
  name: "OutboundCreate",
  components: { Plus },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const formRef = ref()
    const isEdit = ref(false)
    const emergency = ref(false)
    const saving = ref(false)
    const submitting = ref(false)
    const warehouseList = ref([])
    const materialList = ref([])
    const materialOptions = ref({})
    const materialSearching = ref(false)

    const loadMaterial = async (keyword) => {
      materialSearching.value = true
      try {
        const params = { page: 1, page_size: 200, is_active: true }
        if (keyword) params.search = keyword
        const res = await materialAPI.list(params)
        const raw = res.data?.list || []
        const list = raw.map(m => ({
          id: m.id,
          material_code: m.code || m.material_code,
          material_name: m.name || m.material_name,
          specification: m.specification,
          unit: m.unit,
          inventory_count: m.inventory_count || 0,
        }))
        return list
      } catch (error) {
        console.error(error)
        return []
      } finally {
        materialSearching.value = false
      }
    }

    // 仅存储输入的关键词，不发起搜索
    const handleQueryInput = (query, index) => {
      if (form.items[index]) {
        form.items[index]._searchQuery = query
      }
    }

    // 按 Enter 键时触发远程搜索
    const handleSearchEnter = async (index) => {
      const item = form.items[index]
      if (!item) return
      const query = item._searchQuery || ''
      item._searching = true
      try {
        const list = await loadMaterial(query || undefined)
        materialOptions.value = { ...materialOptions.value, [index]: list }
      } finally {
        item._searching = false
      }
    }

    // 下拉展开时加载初始数据
    const handleVisibleChange = async (visible, index) => {
      if (visible && !materialOptions.value[index]) {
        form.items[index]._searching = true
        try {
          const list = await loadMaterial()
          materialOptions.value = { ...materialOptions.value, [index]: list }
        } finally {
          form.items[index]._searching = false
        }
      }
    }

    const form = reactive({
      outbound_type: "requisition",
      destination_warehouse_id: "",
      outbound_date: new Date().toISOString().split("T")[0],
      recipient_name: "",
      recipient_department: "",
      remark: "",
      items: [],
    })

    const validateDestinationWarehouse = (_rule, value, callback) => {
      if (form.outbound_type === "transfer_out" && !value) {
        return callback(new Error("请选择目的库房"))
      }
      callback()
    }

    const rules = {
      outbound_type: [{ required: true, message: "请选择出库类型", trigger: "change" }],
      destination_warehouse_id: [{ validator: validateDestinationWarehouse, trigger: "change" }],
      outbound_date: [{ required: true, message: "请选择出库日期", trigger: "change" }],
    }

    const totalQuantity = computed(() =>
      form.items.reduce((sum, item) => sum + (item.quantity || 0), 0)
    )

    const loadWarehouse = async () => {
      try {
        const res = await warehouseAPI.list()
        const raw = res.data?.list || res.data || []
        warehouseList.value = Array.isArray(raw) ? raw : []
      } catch (error) {
        console.error(error)
      }
    }

    // 查询物料在各仓库的库存分布
    const loadStockSummary = async (materialId) => {
      try {
        const res = await inventoryAPI.getMaterialStockSummary(materialId)
        return res.data || []
      } catch (error) {
        console.error(error)
        return []
      }
    }

    const handleMaterialChange = async (index, materialId) => {
      const item = form.items[index]
      // 清除之前的选择
      item._warehouse_id = ""
      item.location_id = ""
      item._stockWarehouses = []
      item._warehouseLocations = []
      item._maxQuantity = 0

      if (!materialId) {
        item.material_code = ""
        item.specification = ""
        item.unit = ""
        item.quantity = 1
        return
      }

      // 从物料列表中找到选中的物料信息
      const allOpts = materialOptions.value[index] || materialList.value
      const material = allOpts.find((m) => m.id === materialId)
      if (material) {
        item.material_code = material.material_code
        item.specification = material.specification
        item.unit = material.unit
        item.quantity = 1
      }

      // 加载该物料的库存概括（按仓库）
      item._loadingStock = true
      const warehouses = await loadStockSummary(materialId)
      item._stockWarehouses = warehouses
      item._loadingStock = false

      if (warehouses.length === 0) {
        ElMessage.warning(`物料「${item.material_code || ''}」在所有仓库均无可用库存`)
      }
    }

    const handleWarehouseChange = (index, warehouseId) => {
      const item = form.items[index]
      item.location_id = ""
      item._warehouseLocations = []
      item._maxQuantity = 0

      if (!warehouseId) return

      const wh = item._stockWarehouses.find(w => w.warehouse_id === warehouseId)
      if (wh) {
        item._warehouseLocations = wh.locations || []
        item._maxQuantity = wh.total_quantity
        // 如果只有一个库位，自动选中
        if (wh.locations.length === 1) {
          item.location_id = wh.locations[0].location_id
        }
      }
    }

    const handleLocationChange = (index) => {
      const item = form.items[index]
      if (item.location_id) {
        const loc = item._warehouseLocations.find(l => l.location_id === item.location_id)
        if (loc) {
          item._maxQuantity = loc.quantity
          // 如果当前数量超过该库位库存，自动调整
          if (item.quantity > loc.quantity) {
            item.quantity = loc.quantity
          }
        }
      }
    }

    const handleAddRow = () => {
      form.items.push({
        material_id: "",
        material_code: "",
        specification: "",
        unit: "",
        quantity: 1,
        batch_no: "",
        location_id: "",
        _warehouse_id: "",
        _stockWarehouses: [],
        _warehouseLocations: [],
        _maxQuantity: 0,
        _loadingStock: false,
        _loadingLocations: false,
        _searching: false,
        _searchQuery: "",
      })
    }

    const handleRemoveRow = (index) => {
      form.items.splice(index, 1)
    }

    const validateItems = () => {
      if (form.items.length === 0) {
        ElMessage.warning("请至少添加一条出库物料")
        return false
      }
      for (let i = 0; i < form.items.length; i++) {
        const item = form.items[i]
        if (!item.material_id) {
          ElMessage.warning(`第 ${i + 1} 行物料未选择`)
          return false
        }
        if (!item._warehouse_id) {
          ElMessage.warning(`第 ${i + 1} 行「${item.material_code || ''}」请选择仓库`)
          return false
        }
        if (!item.location_id) {
          ElMessage.warning(`第 ${i + 1} 行「${item.material_code || ''}」请选择库位`)
          return false
        }
        if (!item.quantity || item.quantity < 1) {
          ElMessage.warning(`第 ${i + 1} 行出库数量无效`)
          return false
        }
        if (item.quantity > item._maxQuantity) {
          ElMessage.warning(`第 ${i + 1} 行「${item.material_code || ''}」出库数量超过该库位可用库存（${item._maxQuantity}）`)
          return false
        }
      }
      return true
    }

    const buildPayload = (asDraft) => {
      const destWarehouse = warehouseList.value.find(
        (w) => w.id === form.destination_warehouse_id
      )
      return {
        outbound_type: form.outbound_type,
        destination_warehouse: destWarehouse?.warehouse_name || destWarehouse?.name || undefined,
        recipient_name: form.recipient_name || undefined,
        recipient_department: form.recipient_department || undefined,
        reason: form.remark || undefined,
        save_as_draft: asDraft,
        items: form.items.map((item) => ({
          material_id: item.material_id,
          quantity: item.quantity,
          location_id: item.location_id,
          batch_no: item.batch_no || undefined,
        })),
      }
    }

    const handleBack = () => {
      router.back()
    }

    const handleSave = async () => {
      const valid = await formRef.value.validate().catch(() => false)
      if (!valid) return
      if (!validateItems()) return

      saving.value = true
      try {
        const payload = buildPayload(true)
        await outboundAPI.create(payload)
        ElMessage.success("草稿保存成功")
        router.push("/outbound/list")
      } catch (error) {
        const msg = error?.response?.data?.detail || error?.message || "保存失败"
        ElMessage.error(msg)
      } finally {
        saving.value = false
      }
    }

    const handleSubmit = async () => {
      const valid = await formRef.value.validate().catch(() => false)
      if (!valid) return
      if (!validateItems()) return

      submitting.value = true
      try {
        const payload = buildPayload(false)
        await outboundAPI.createAndSubmit(payload)
        ElMessage.success("提交审核成功")
        router.push("/outbound/list")
      } catch (error) {
        const msg = error?.response?.data?.detail || error?.message || "提交失败"
        ElMessage.error(msg)
      } finally {
        submitting.value = false
      }
    }

    const handleEmergencySubmit = async () => {
      const valid = await formRef.value.validate().catch(() => false)
      if (!valid) return
      if (!validateItems()) return
      if (!form.recipient_name) {
        ElMessage.warning("紧急领料须填写领用人")
        return
      }

      submitting.value = true
      try {
        const payload = buildPayload(false)
        payload.emergency = true
        await outboundAPI.createAndSubmit(payload)
        ElMessage.success("紧急领料出库成功，请等待事后审批")
        router.push("/outbound/list")
      } catch (error) {
        const msg = error?.response?.data?.detail || error?.message || "紧急出库失败"
        ElMessage.error(msg)
      } finally {
        submitting.value = false
      }
    }

    onMounted(async () => {
      loadWarehouse()
      materialList.value = await loadMaterial()
      if (route.query.id) {
        isEdit.value = true
      }
    })

    return {
      Plus,
      formRef, isEdit, emergency, saving, submitting,
      form, rules, warehouseList,
      materialList, materialOptions, materialSearching,
      totalQuantity,
      handleQueryInput, handleSearchEnter, handleVisibleChange,
      handleMaterialChange, handleWarehouseChange, handleLocationChange,
      handleAddRow, handleRemoveRow,
      handleBack, handleSave, handleSubmit, handleEmergencySubmit,
    }
  },
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.toolbar { margin-bottom: 15px; display: flex; align-items: center; gap: 12px; }
.toolbar-tip { font-size: 12px; color: #909399; }
.toolbar-tip b { color: #409eff; }
.table-footer { margin-top: 16px; display: flex; justify-content: space-between; align-items: center; }
.total-info { font-size: 14px; color: #606266; }
.total-info b { color: #409eff; }

.material-option { display: flex; align-items: center; gap: 8px; }
.mat-code { color: #409eff; font-weight: 500; font-size: 12px; background: #ecf5ff; padding: 0 6px; border-radius: 3px; }
.mat-name { color: #303133; }
.mat-spec { color: #909399; font-size: 12px; }
.mat-stock { color: #67c23a; font-size: 12px; font-weight: 500; white-space: nowrap; }
.mat-no-stock { color: #f56c6c; }
</style>
