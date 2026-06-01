<template>
  <div class="warehouse-map">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库房平面图</span>
          <div class="header-right">
            <el-select v-model="warehouseId" placeholder="请选择仓库" clearable style="width:220px" @change="onWarehouseChange">
              <el-option v-for="wh in warehouses" :key="wh.id" :label="wh.name" :value="wh.id" />
            </el-select>
            <el-button v-if="warehouseId" size="small" :type="editMode ? 'warning' : 'primary'" @click="toggleEdit">
              {{ editMode ? '退出编辑' : '编辑库位' }}
            </el-button>
          </div>
        </div>
      </template>

      <div v-if="!warehouseId" class="empty-hint">请选择仓库查看平面图</div>

      <div v-else-if="loading" v-loading="loading" style="min-height:200px"></div>

      <div v-else>
        <!-- 图例 -->
        <div class="legend">
          <div class="legend-item"><span class="dot free"></span> 空闲 (&lt;20%)</div>
          <div class="legend-item"><span class="dot partial"></span> 使用中 (20-80%)</div>
          <div class="legend-item"><span class="dot full"></span> 满仓 (&gt;80%)</div>
          <div class="legend-item"><span class="dot disabled"></span> 已停用</div>
          <div class="legend-item"><span class="dot empty-cell"></span> 空位</div>
        </div>

        <!-- 统计 -->
        <el-row :gutter="16" class="stat-row">
          <el-col :span="6"><el-statistic title="总库位" :value="allLocations.length" /></el-col>
          <el-col :span="6"><el-statistic title="空闲" :value="freeCount" /></el-col>
          <el-col :span="6"><el-statistic title="使用中" :value="partialCount" /></el-col>
          <el-col :span="6"><el-statistic title="满仓" :value="fullCount" /></el-col>
        </el-row>

        <!-- 每个层级的网格 -->
        <div v-for="(grid, level) in levelGrids" :key="level" class="level-section">
          <div class="level-header">
            <span class="level-label">第 {{ level }} 层</span>
            <div v-if="editMode" class="level-controls">
              <span class="ctrl-label">列数:</span>
              <el-input-number v-model="grid.columns" :min="1" :max="20" size="small" style="width:90px" @change="rebuildGrid(level)" />
              <el-button size="small" type="primary" @click="addCell(level)">+ 库位</el-button>
              <el-button size="small" type="danger" plain @click="removeLevel(level)">删层</el-button>
            </div>
          </div>

          <div class="shelf-grid" :style="{ gridTemplateColumns: `repeat(${grid.columns}, 1fr)` }">
            <div
              v-for="(cell, idx) in grid.cells"
              :key="cell._key || idx"
              :class="['location-cell', cell._empty ? 'empty' : statusClass(cell), { 'edit-mode': editMode }]"
              @click="editMode ? openCellEditor(level, idx) : cell._empty ? null : showDetail(cell)"
            >
              <template v-if="!cell._empty">
                <span class="cell-code">{{ cell.code }}</span>
                <span class="cell-pct">{{ cell.usage_rate }}%</span>
                <span v-if="editMode" class="cell-actions">
                  <el-button size="small" circle type="danger" :icon="Delete" @click.stop="deleteCell(level, idx)" />
                </span>
              </template>
              <template v-else>
                <span v-if="editMode" class="cell-add">+</span>
              </template>
            </div>
          </div>
        </div>

        <div v-if="!Object.keys(levelGrids).length && !loading" class="empty-hint">该仓库暂无库位数据</div>

        <div v-if="editMode && warehouseId" class="add-level-area">
          <el-button type="primary" plain @click="addLevel">+ 新增层级</el-button>
        </div>
      </div>
    </el-card>

    <!-- 库位详情弹窗 -->
    <el-dialog v-model="detailVisible" :title="detailTitle" width="600px" destroy-on-close>
      <div v-if="detailLoading" v-loading="detailLoading" style="min-height:100px"></div>
      <div v-else>
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="库位编码">{{ detailData.code }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag v-if="detailData.is_active !== false" type="success" size="small">启用</el-tag>
            <el-tag v-else type="info" size="small">停用</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="容量">{{ detailData.capacity || 0 }} {{ detailData.capacity_unit || 'm³' }}</el-descriptions-item>
          <el-descriptions-item label="已用">{{ detailData.used_space || 0 }} {{ detailData.capacity_unit || 'm³' }}</el-descriptions-item>
          <el-descriptions-item label="使用率">{{ (detailData.usage_rate || 0).toFixed(1) }}%</el-descriptions-item>
          <el-descriptions-item label="货架">{{ detailData.shelf_code || '-' }}</el-descriptions-item>
        </el-descriptions>

        <h4 style="margin-top:16px">存放物料</h4>
        <el-table :data="detailData.inventories || []" border size="small" empty-text="该库位暂无库存">
          <el-table-column prop="material_code" label="物料编码" width="120" />
          <el-table-column prop="material_name" label="物料名称" min-width="150" />
          <el-table-column prop="quantity" label="数量" width="80" />
          <el-table-column prop="unit" label="单位" width="60" />
        </el-table>
      </div>
    </el-dialog>

    <!-- 库位编辑弹窗 -->
    <el-dialog v-model="editVisible" :title="editForm.id ? '编辑库位' : '新增库位'" width="500px" destroy-on-close @closed="resetEditForm">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="库位编码" required>
          <el-input v-model="editForm.code" placeholder="如 A-01" />
        </el-form-item>
        <el-form-item label="容量">
          <el-input-number v-model="editForm.capacity" :min="0" :step="0.1" style="width:100%" />
        </el-form-item>
        <el-form-item label="单位">
          <el-input v-model="editForm.capacity_unit" placeholder="m³ / 吨 / 件" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="editForm.is_active" active-text="启用" inactive-text="停用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveCell">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete } from '@element-plus/icons-vue'
import { warehouseAPI, inventoryAPI } from '@/api/services'

export default {
  name: 'WarehouseMap',
  setup() {
    const warehouseId = ref(null)
    const warehouses = ref([])
    const loading = ref(false)
    const editMode = ref(false)

    const allLocations = ref([])
    const levelGrids = reactive({})

    const freeCount = computed(() => allLocations.value.filter(l => l.is_active && l.usage_rate < 20).length)
    const partialCount = computed(() => allLocations.value.filter(l => l.is_active && l.usage_rate >= 20 && l.usage_rate < 80).length)
    const fullCount = computed(() => allLocations.value.filter(l => l.is_active && l.usage_rate >= 80).length)

    const statusClass = (cell) => {
      if (!cell.is_active || cell.is_active === false) return 'disabled'
      if (cell.usage_rate >= 80) return 'full'
      if (cell.usage_rate >= 20) return 'partial'
      return 'free'
    }

    const detailVisible = ref(false)
    const detailLoading = ref(false)
    const detailTitle = ref('')
    const detailData = ref({})

    const editVisible = ref(false)
    const saving = ref(false)
    const editForm = reactive({
      id: null, code: '', capacity: 0, capacity_unit: 'm³',
      is_active: true, level: 1, position: '',
    })
    let editingCell = { level: null, idx: null }

    // ---- Grid building ----
    const rebuildGrid = (level) => {
      const grid = levelGrids[level]
      if (!grid) return
      const cols = grid.columns
      const locs = grid.cells.filter(c => !c._empty)
      const newCells = []
      for (let i = 0; i < locs.length; i++) {
        newCells.push({ ...locs[i], _key: `loc-${locs[i].id || i}` })
      }
      while (newCells.length % cols !== 0 || newCells.length < cols) {
        newCells.push({ _empty: true, _key: `empty-${level}-${newCells.length}` })
      }
      grid.cells = newCells
    }

    const buildAllGrids = () => {
      Object.keys(levelGrids).forEach(k => delete levelGrids[k])
      const grouped = {}
      allLocations.value.forEach(loc => {
        const lv = loc.level || 1
        if (!grouped[lv]) grouped[lv] = []
        grouped[lv].push(loc)
      })
      const allLevels = Object.keys(grouped).map(Number).sort((a, b) => a - b)
      if (!allLevels.length) allLevels.push(1)

      allLevels.forEach(lv => {
        const locs = grouped[lv] || []
        locs.sort((a, b) => {
          const pa = parsePosition(a.position)
          const pb = parsePosition(b.position)
          if (pa[0] !== pb[0]) return pa[0] - pb[0]
          return pa[1] - pb[1]
        })
        let maxCol = 1
        locs.forEach(l => { const [,c] = parsePosition(l.position); if (c > maxCol) maxCol = c })
        const cols = Math.max(maxCol, Math.ceil(Math.sqrt(locs.length)) || 1)

        const cells = locs.map((l, i) => ({ ...l, _key: `loc-${l.id || i}` }))
        while (cells.length % cols !== 0) {
          cells.push({ _empty: true, _key: `empty-${lv}-${cells.length}` })
        }
        levelGrids[lv] = { columns: cols, cells }
      })
    }

    const parsePosition = (pos) => {
      if (!pos) return [0, 0]
      const parts = pos.split(/[-,\s]+/)
      const nums = parts.map(p => parseInt(p)).filter(n => !isNaN(n))
      return [nums[0] || 0, nums[1] || 0]
    }

    const addCell = (level) => {
      const grid = levelGrids[level]
      if (!grid) return
      const newPos = `${level}-${grid.cells.length}`
      openEditorForNew(level, newPos)
    }

    const deleteCell = async (level, idx) => {
      const grid = levelGrids[level]
      if (!grid) return
      const cell = grid.cells[idx]
      if (cell._empty || !cell.id) return
      try { await ElMessageBox.confirm(`确认删除库位 "${cell.code}"？`, '删除库位', { type: 'warning' }) } catch { return }
      try {
        await warehouseAPI.deleteLocation(cell.id)
        ElMessage.success('已删除')
        await loadLocations()
        buildAllGrids()
      } catch (e) { ElMessage.error(e.message || '删除失败') }
    }

    const openCellEditor = (level, idx) => {
      const grid = levelGrids[level]
      if (!grid) return
      const cell = grid.cells[idx]
      editingCell = { level, idx }
      if (cell._empty) {
        openEditorForNew(level, `${level}-${idx}`)
      } else {
        Object.assign(editForm, {
          id: cell.id, code: cell.code || '', capacity: cell.capacity || 0,
          capacity_unit: cell.capacity_unit || 'm³', is_active: cell.is_active !== false,
          level: cell.level || level, position: cell.position || '',
        })
        editVisible.value = true
      }
    }

    const openEditorForNew = (level, pos) => {
      resetEditForm()
      editForm.level = level
      editForm.position = pos
      editVisible.value = true
    }

    const resetEditForm = () => {
      Object.assign(editForm, { id: null, code: '', capacity: 0, capacity_unit: 'm³', is_active: true, level: 1, position: '' })
      editingCell = { level: null, idx: null }
    }

    const saveCell = async () => {
      if (!editForm.code.trim()) { ElMessage.warning('请输入库位编码'); return }
      saving.value = true
      try {
        const payload = {
          code: editForm.code, capacity: editForm.capacity,
          capacity_unit: editForm.capacity_unit, is_active: editForm.is_active,
          level: editForm.level, position: editForm.position,
          warehouse_id: warehouseId.value,
        }
        if (editForm.id) {
          await warehouseAPI.updateLocation(editForm.id, payload)
          ElMessage.success('库位已更新')
        } else {
          await warehouseAPI.createLocation(payload)
          ElMessage.success('库位已创建')
        }
        editVisible.value = false
        await loadLocations()
        buildAllGrids()
      } catch (e) { ElMessage.error(e.message || '保存失败') } finally { saving.value = false }
    }

    const addLevel = () => {
      const existing = Object.keys(levelGrids).map(Number)
      const next = existing.length ? Math.max(...existing) + 1 : 1
      levelGrids[next] = { columns: 4, cells: [{ _empty: true, _key: `empty-${next}-0` }] }
    }

    const removeLevel = async (level) => {
      const grid = levelGrids[level]
      if (!grid) return
      const hasReal = grid.cells.some(c => !c._empty)
      if (hasReal) {
        try { await ElMessageBox.confirm(`第 ${level} 层还有库位数据，确认删除整个层级？`, '警告', { type: 'warning' }) } catch { return }
      }
      for (const cell of grid.cells.filter(c => !c._empty && c.id)) {
        try { await warehouseAPI.deleteLocation(cell.id) } catch (e) { /* continue */ }
      }
      delete levelGrids[level]
      await loadLocations()
      buildAllGrids()
      ElMessage.success(`第 ${level} 层已删除`)
    }

    const loadLocations = async () => {
      if (!warehouseId.value) return
      const res = await warehouseAPI.getLocations(warehouseId.value)
      const list = (res.data?.list || []).map(l => {
        const used = l.used_space || 0
        const cap = l.capacity || 0
        const usage_rate = cap > 0 ? Math.min(100, Math.round(used / cap * 1000) / 10) : (used > 0 ? 100 : 0)
        return { ...l, used_space: used, usage_rate }
      })
      allLocations.value = list
    }

    const loadMap = async () => {
      if (!warehouseId.value) return
      loading.value = true
      try { await loadLocations(); buildAllGrids() } catch (e) { ElMessage.error('加载库位数据失败') }
      finally { loading.value = false }
    }

    const toggleEdit = () => {
      editMode.value = !editMode.value
      if (!editMode.value) { loadMap() } else { buildAllGrids() }
    }

    const onWarehouseChange = () => {
      editMode.value = false
      Object.keys(levelGrids).forEach(k => delete levelGrids[k])
      allLocations.value = []
      loadMap()
    }

    const showDetail = async (cell) => {
      if (cell._empty) return
      detailTitle.value = `库位 ${cell.code} 详情`
      detailData.value = cell
      detailVisible.value = true
      detailLoading.value = true
      try {
        const res = await inventoryAPI.query({ location_id: cell.id, limit: 100 })
        detailData.value.inventories = res.data?.list || []
      } catch (e) { detailData.value.inventories = [] }
      finally { detailLoading.value = false }
    }

    const loadWarehouses = async () => {
      try {
        const res = await warehouseAPI.list()
        warehouses.value = res.data?.list || []
      } catch (e) { /* ignore */ }
    }

    onMounted(() => { loadWarehouses() })

    return {
      warehouseId, warehouses, loading, editMode,
      allLocations, levelGrids, freeCount, partialCount, fullCount, statusClass,
      rebuildGrid, buildAllGrids, addCell, deleteCell,
      openCellEditor, addLevel, removeLevel, toggleEdit, onWarehouseChange,
      loadMap, showDetail,
      detailVisible, detailLoading, detailTitle, detailData,
      editVisible, saving, editForm, resetEditForm, saveCell,
      Delete,
    }
  },
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.header-right { display: flex; gap: 10px; align-items: center; }
.empty-hint { text-align: center; padding: 60px 0; color: #909399; font-size: 14px; }

.legend { display: flex; gap: 20px; flex-wrap: wrap; margin-bottom: 16px; }
.legend-item { display: flex; align-items: center; gap: 6px; font-size: 13px; color: #606266; }
.dot { width: 14px; height: 14px; border-radius: 3px; display: inline-block; }
.dot.free { background: #67c23a; }
.dot.partial { background: #e6a23c; }
.dot.full { background: #f56c6c; }
.dot.disabled { background: #c0c4cc; }
.dot.empty-cell { background: #fff; border: 1px dashed #b0b8c5; }

.stat-row { margin-bottom: 20px; }

.level-section { margin-bottom: 24px; }
.level-header { display: flex; align-items: center; gap: 16px; margin-bottom: 8px; }
.level-label { font-size: 14px; font-weight: 600; color: #303133; padding-left: 4px; border-left: 3px solid #409eff; white-space: nowrap; }
.level-controls { display: flex; align-items: center; gap: 8px; }

.shelf-grid { display: grid; gap: 6px; }

.location-cell {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 10px 6px; border-radius: 6px; cursor: pointer; transition: all 0.2s;
  min-height: 60px; border: 1px solid transparent; position: relative;
}
.location-cell:hover { transform: scale(1.03); box-shadow: 0 2px 8px rgba(0,0,0,0.15); }
.location-cell .cell-code { font-size: 12px; font-weight: 600; }
.location-cell .cell-pct { font-size: 11px; margin-top: 2px; }
.location-cell .cell-actions { position: absolute; top: 2px; right: 2px; display: none; }
.location-cell.edit-mode:hover .cell-actions { display: flex; }
.location-cell .cell-add { font-size: 24px; color: #c0c4cc; font-weight: 300; }

.location-cell.free { background: #f0f9eb; border-color: #b3e19d; color: #529b2e; }
.location-cell.partial { background: #fdf6ec; border-color: #f3d19e; color: #b88230; }
.location-cell.full { background: #fef0f0; border-color: #fab6b6; color: #c45656; }
.location-cell.disabled { background: #f5f7fa; border-color: #e4e7ed; color: #c0c4cc; cursor: not-allowed; }
.location-cell.empty { background: #fafbfc; border: 1px dashed #dcdfe6; color: #c0c4cc; cursor: default; }
.location-cell.empty.edit-mode { cursor: pointer; }
.location-cell.empty.edit-mode:hover { border-color: #409eff; color: #409eff; background: #ecf5ff; }

.add-level-area { margin-top: 16px; text-align: center; }
</style>
