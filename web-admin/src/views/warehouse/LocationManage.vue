<template>
  <div class="location-manage">
    <el-card>
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <el-button text @click="handleBack" :icon="ArrowLeft">返回</el-button>
            <span class="header-title">{{ warehouseName }} — 库位管理</span>
          </div>
          <el-button type="primary" @click="handleAdd">新增库位</el-button>
          <el-button @click="handleBatchQRCode" :disabled="!selectedLocations.length">批量二维码</el-button>
          <div class="auto-refresh">
            <el-switch v-model="autoRefresh" size="small" @change="toggleAutoRefresh" />
            <el-input-number v-model="refreshInterval" :min="5" :max="300" :step="5" size="small" style="width:90px;margin-left:8px" :disabled="!autoRefresh" @change="startAutoRefresh" />
            <span style="margin-left:4px;font-size:12px;color:#909399">秒刷新</span>
          </div>
        </div>
      </template>

      <!-- 统计概览 -->
      <el-row :gutter="16" class="stat-row">
        <el-col :span="6">
          <el-statistic title="总库位" :value="locationList.length" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="已启用" :value="activeCount" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="有库存" :value="stockCount" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="空间使用率" :value="avgUsageRate + '%'" />
        </el-col>
      </el-row>

      <!-- 库位列表 -->
      <el-table :data="locationList" v-loading="loading" border stripe row-key="id" @selection-change="handleSelectionChange" @expand-change="handleExpandChange">
        <el-table-column type="selection" width="44" align="center" />
        <el-table-column type="index" label="序号" width="55" />
        <el-table-column prop="code" label="库位编码" width="130" sortable />
        <el-table-column label="货架" width="100">
          <template #default="{ row }">{{ row.shelf_code || '-' }}</template>
        </el-table-column>
        <el-table-column prop="level" label="层" width="60" />
        <el-table-column prop="position" label="位" width="60" />
        <el-table-column label="容量" width="180" sortable prop="capacity">
          <template #default="{ row }">
            <div class="capacity-bar">
              <el-progress
                :percentage="Math.min(row.usage_rate || 0, 100)"
                :status="(row.usage_rate || 0) >= 90 ? 'exception' : (row.usage_rate || 0) >= 60 ? 'warning' : 'success'"
                :stroke-width="12"
                :format="() => `${row.used_space || 0}/${row.capacity || 0} ${row.capacity_unit || 'm³'}`"
              />
            </div>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-switch
              v-model="row.is_active"
              :loading="row._toggling"
              @change="(v) => toggleStatus(row, v)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>

        <!-- 展开行：库位库存详情 -->
        <template #expand="{ row }">
          <div v-if="row._detail" class="expand-content">
            <div class="expand-section">
              <h4>存放物料</h4>
              <el-table :data="row._detail.inventories || []" size="small" border>
                <el-table-column prop="material_code" label="物料编码" width="120" />
                <el-table-column prop="material_name" label="物料名称" min-width="160" />
                <el-table-column prop="category_name" label="分类" width="100" />
                <el-table-column prop="quantity" label="数量" width="80" />
                <el-table-column prop="unit" label="单位" width="60" />
                <el-table-column label="单件体积" width="100">
                  <template #default="{ row }">{{ row.unit_volume }} {{ row.volume_unit || 'm³' }}</template>
                </el-table-column>
                <el-table-column label="占用空间" width="110">
                  <template #default="{ row }">{{ row.space_used }} {{ row.volume_unit || 'm³' }}</template>
                </el-table-column>
              </el-table>
              <div v-if="!(row._detail.inventories || []).length" class="empty-tip">该库位暂无库存</div>
            </div>
            <div class="expand-section">
              <h4>相邻库位</h4>
              <div class="neighbor-tags" v-if="(row._detail.neighbor_locations || []).length">
                <el-tag v-for="nl in row._detail.neighbor_locations" :key="nl.id" size="small" effect="plain">
                  {{ nl.code }}
                </el-tag>
              </div>
              <span v-else class="empty-tip">无相邻库位</span>
            </div>
          </div>
          <div v-else class="expand-loading">加载中...</div>
        </template>
      </el-table>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="库位编码" prop="code">
          <el-input v-model="form.code" placeholder="如 A-01-01" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="所属货架" prop="shelf_id">
          <el-select v-model="form.shelf_id" placeholder="请选择货架" style="width: 100%">
            <el-option v-for="s in shelfList" :key="s.id" :label="s.code" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="层" prop="level">
              <el-input-number v-model="form.level" :min="1" :max="10" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="位" prop="position">
              <el-input v-model="form.position" maxlength="1" placeholder="A/B/C" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="16">
            <el-form-item label="容量" prop="capacity">
              <el-input-number v-model="form.capacity" :min="0" :precision="2" :step="10" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="单位">
              <el-select v-model="form.capacity_unit" style="width: 100%">
                <el-option label="m³" value="m³" />
                <el-option label="dm³" value="dm³" />
                <el-option label="L" value="L" />
                <el-option label="ft³" value="ft³" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <div class="form-hint" style="margin-top:-18px;margin-bottom:18px;font-size:12px;color:#909399">容量为体积单位，用于计算库位空间使用率</div>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from "vue"
import { useRouter, useRoute } from "vue-router"
import { ElMessage, ElMessageBox } from "element-plus"
import { ArrowLeft } from "@element-plus/icons-vue"
import { warehouseAPI, qrcodeAPI } from "@/api/services"

export default {
  name: "LocationManage",
  components: { ArrowLeft },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const warehouseId = computed(() => Number(route.params.warehouseId))
    const warehouseName = ref("")
    const loading = ref(false)
    const locationList = ref([])
    const selectedLocations = ref([])
    const shelfList = ref([])
    const dialogVisible = ref(false)
    const dialogTitle = ref("新增库位")
    const isEdit = ref(false)
    const autoRefresh = ref(true)
    const refreshInterval = ref(30)
    const formRef = ref()
    let refreshTimer = null

    const form = reactive({
      id: null, code: "", shelf_id: "", level: 1, position: "A", capacity: 100, capacity_unit: "m³",
    })

    const rules = {
      code: [{ required: true, message: "请输入库位编码", trigger: "blur" }],
      shelf_id: [{ required: true, message: "请选择货架", trigger: "change" }],
    }

    const activeCount = computed(() => locationList.value.filter((l) => l.is_active).length)
    const stockCount = computed(() => {
      return locationList.value.filter((l) => (l._detail?.inventories || []).length > 0).length
    })
    const avgUsageRate = computed(() => {
      const withCap = locationList.value.filter((l) => l.capacity > 0)
      if (!withCap.length) return 0
      const total = withCap.reduce((s, l) => s + (l.usage_rate || 0), 0)
      return (total / withCap.length).toFixed(1)
    })

    const loadWarehouse = async () => {
      try {
        const res = await warehouseAPI.list()
        const list = res.data?.list || []
        const wh = list.find((w) => w.id === warehouseId.value)
        if (wh) warehouseName.value = wh.name || wh.warehouse_name || ""
      } catch (e) { console.error(e) }
    }

    const loadLocations = async () => {
      loading.value = true
      try {
        const res = await warehouseAPI.getLocations(warehouseId.value)
        const list = (res.data?.list || []).map((l) => ({
          ...l,
          usage_rate: l.capacity > 0 ? Math.round((l.used_space || 0) / l.capacity * 100 * 10) / 10 : 0,
          _detail: null,
          _toggling: false,
        }))
        locationList.value = list
      } catch (e) { console.error(e) }
      finally { loading.value = false }
    }

    const loadShelves = async () => {
      try {
        const res = await warehouseAPI.getShelves(warehouseId.value)
        shelfList.value = res.data?.list || []
      } catch (e) { console.error(e) }
    }

    const loadLocationDetail = async (location) => {
      try {
        const res = await warehouseAPI.getLocationDetail(location.id)
        location._detail = res.data
      } catch (e) {
        console.error(e)
        location._detail = { inventories: [], neighbor_locations: [] }
      }
    }

    const handleExpandChange = async (row, expanded) => {
      if (expanded && !row._detail) {
        await loadLocationDetail(row)
      }
    }

    const toggleStatus = async (row, val) => {
      row._toggling = true
      try {
        await warehouseAPI.updateLocation(row.id, { is_active: val })
        ElMessage.success(val ? "已启用" : "已禁用")
      } catch (e) {
        row.is_active = !val
        ElMessage.error("操作失败")
      } finally {
        row._toggling = false
      }
    }

    const handleSelectionChange = (rows) => {
      selectedLocations.value = rows
    }

    const handleBatchQRCode = async () => {
      if (!selectedLocations.value.length) {
        ElMessage.warning('请先选中库位')
        return
      }
      try {
        const texts = selectedLocations.value.map(r => r.code)
        const res = await qrcodeAPI.printSheet({ texts })
        const blob = new Blob([res], { type: 'application/pdf' })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = '库位二维码打印页.pdf'
        link.click()
        window.URL.revokeObjectURL(url)
        ElMessage.success('二维码打印页已生成')
      } catch (error) {
        ElMessage.error('生成二维码失败')
      }
    }

    const handleBack = () => router.push("/warehouse/list")

    const handleAdd = () => {
      Object.assign(form, { id: null, code: "", shelf_id: "", level: 1, position: "A", capacity: 100, capacity_unit: "m³" })
      isEdit.value = false
      dialogTitle.value = "新增库位"
      dialogVisible.value = true
    }

    const handleEdit = (row) => {
      Object.assign(form, {
        id: row.id, code: row.code, shelf_id: row.shelf_id,
        level: row.level, position: row.position, capacity: row.capacity,
        capacity_unit: row.capacity_unit || "m³",
      })
      isEdit.value = true
      dialogTitle.value = "编辑库位"
      dialogVisible.value = true
    }

    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm(`确定删除库位「${row.code}」吗？`, "提示", { type: "warning" })
        await warehouseAPI.deleteLocation(row.id)
        ElMessage.success("删除成功")
        loadLocations()
      } catch (e) {
        if (e !== "cancel") ElMessage.error(e?.response?.data?.detail || e?.message || "删除失败")
      }
    }

    const handleSubmit = async () => {
      try {
        await formRef.value.validate()
        if (isEdit.value) {
          await warehouseAPI.updateLocation(form.id, {
            code: form.code, capacity: form.capacity, is_active: true,
          })
          ElMessage.success("更新成功")
        } else {
          await warehouseAPI.createLocation({
            warehouse_id: warehouseId.value,
            shelf_id: form.shelf_id,
            code: form.code,
            level: form.level,
            position: form.position,
            capacity: form.capacity,
            capacity_unit: form.capacity_unit,
          })
          ElMessage.success("创建成功")
        }
        dialogVisible.value = false
        loadLocations()
      } catch (e) {
        if (e?.response?.data?.detail) ElMessage.error(e.response.data.detail)
      }
    }

    const startAutoRefresh = () => {
      stopAutoRefresh()
      if (autoRefresh.value && refreshInterval.value > 0) {
        refreshTimer = setInterval(loadLocations, refreshInterval.value * 1000)
      }
    }
    const stopAutoRefresh = () => {
      if (refreshTimer) { clearInterval(refreshTimer); refreshTimer = null }
    }
    const toggleAutoRefresh = (val) => {
      autoRefresh.value = val
      if (val) startAutoRefresh()
      else stopAutoRefresh()
    }

    onMounted(() => {
      loadWarehouse()
      loadLocations()
      loadShelves()
      startAutoRefresh()
    })
    onBeforeUnmount(() => stopAutoRefresh())

    return {
      ArrowLeft,
      warehouseName, loading, locationList, shelfList,
      dialogVisible, dialogTitle, isEdit, formRef, form, rules,
      activeCount, stockCount, avgUsageRate,
      handleBack, handleAdd, handleEdit, handleDelete,
      handleSubmit, handleExpandChange, toggleStatus,
      selectedLocations, handleSelectionChange, handleBatchQRCode,
      autoRefresh, refreshInterval, toggleAutoRefresh, startAutoRefresh, loadLocations,
    }
  },
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.header-left { display: flex; align-items: center; gap: 8px; }
.header-title { font-size: 16px; font-weight: 600; }
.stat-row { margin-bottom: 20px; }
.capacity-bar { padding-right: 20px; }
.expand-content { padding: 12px 24px; }
.expand-section { margin-bottom: 16px; }
.expand-section h4 { margin: 0 0 8px; font-size: 14px; color: #606266; }
.expand-loading { padding: 20px; text-align: center; color: #909399; }
.empty-tip { font-size: 13px; color: #909399; }
.neighbor-tags { display: flex; gap: 6px; flex-wrap: wrap; }
.form-hint { font-size: 12px; color: #909399; line-height: 1.4; margin-top: 4px; }
.auto-refresh { display: flex; align-items: center; gap: 4px; }
</style>
