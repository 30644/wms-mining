<template>
  <div class="inventory-alert">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存预警</span>
          <el-button type="primary" @click="handleConfig">预警配置</el-button>
        </div>
      </template>
      
      <!-- 统计卡片 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value warning">{{ stats.pending }}</div>
            <div class="stat-label">待处理</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value danger">{{ stats.lowStock }}</div>
            <div class="stat-label">低于安全库存</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value info">{{ stats.overStock }}</div>
            <div class="stat-label">超过上限</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-value success">{{ stats.processed }}</div>
            <div class="stat-label">已处理</div>
          </div>
        </el-col>
      </el-row>
      
      <!-- 搜索区域 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option label="待处理" value="pending" />
            <el-option label="已处理" value="processed" />
          </el-select>
        </el-form-item>
        <el-form-item label="预警类型">
          <el-select v-model="searchForm.alert_type" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option label="低于最低库存" value="low_stock" />
            <el-option label="超过最高库存" value="over_stock" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 表格 -->
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="material_code" label="物料编码" width="120" sortable />
        <el-table-column prop="material_name" label="物料名称" min-width="150" sortable />
        <el-table-column prop="warehouse_name" label="仓库" width="120" sortable />
        <el-table-column prop="current_quantity" label="当前库存" width="100" sortable />
        <el-table-column prop="min_quantity" label="最低库存" width="100" sortable />
        <el-table-column prop="max_quantity" label="最高库存" width="100" sortable />
        <el-table-column prop="alert_type" label="预警类型" width="120" sortable :filters="[{text:'低于最低库存',value:'low_stock'},{text:'超过最高库存',value:'over_stock'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="row.alert_type === 'low_stock' ? 'danger' : 'warning'" size="small">
              {{ row.alert_type === 'low_stock' ? '低于最低库存' : '超过最高库存' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'待处理',value:'pending'},{text:'已处理',value:'processed'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="row.status === 'pending' ? 'warning' : 'success'" size="small">
              {{ row.status === 'pending' ? '待处理' : '已处理' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="预警时间" width="160" sortable />
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button v-if="row.status === 'pending'" type="primary" link @click="handleProcess(row)">处理</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadData"
        @current-change="loadData"
      />
    </el-card>
    
    <!-- 预警配置对话框 -->
    <el-dialog v-model="configVisible" title="预警配置" width="600px">
      <el-form :model="configForm" label-width="100px">
        <el-form-item label="配置范围">
          <el-radio-group v-model="configScope">
            <el-radio label="material">精确物料</el-radio>
            <el-radio label="category">按分类</el-radio>
            <el-radio label="warehouse">按仓库</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="configScope === 'material'" label="物料">
          <el-select v-model="configForm.material_id" placeholder="搜索选择物料" filterable remote :remote-method="searchMaterials" :loading="materialLoading" clearable style="width: 100%">
            <el-option v-for="m in materials" :key="m.id" :label="`${m.code} - ${m.name}`" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="configScope === 'category'" label="分类">
          <el-select v-model="configForm.category_id" placeholder="请选择分类" clearable style="width: 100%">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="configScope === 'warehouse'" label="仓库">
          <el-select v-model="configForm.warehouse_id" placeholder="请选择仓库" clearable style="width: 100%">
            <el-option v-for="w in warehouses" :key="w.id" :label="w.warehouse_name" :value="w.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="最低库存">
          <el-input-number v-model="configForm.min_quantity" :min="0" style="width: 200px" />
        </el-form-item>
        <el-form-item label="最高库存">
          <el-input-number v-model="configForm.max_quantity" :min="0" style="width: 200px" />
        </el-form-item>
        <el-form-item label="启用状态">
          <el-switch v-model="configForm.enabled" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="configVisible = false">取消</el-button>
        <el-button type="primary" @click="handleConfigSubmit">保存</el-button>
      </template>
    </el-dialog>
    
    <!-- 处理预警对话框 -->
    <el-dialog v-model="processVisible" title="处理预警" width="500px">
      <el-form label-width="100px">
        <el-form-item label="处理方式">
          <el-radio-group v-model="processForm.method">
            <el-radio label="purchase">生成采购计划</el-radio>
            <el-radio label="ignore">忽略</el-radio>
            <el-radio label="manual">手动处理</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="处理备注">
          <el-input v-model="processForm.remark" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="processVisible = false">取消</el-button>
        <el-button type="primary" @click="handleProcessSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { inventoryAlertAPI, warehouseAPI, materialAPI } from '@/api/services'

export default {
  name: 'InventoryAlert',
  setup() {
    const loading = ref(false)
    const configVisible = ref(false)
    const processVisible = ref(false)
    const tableData = ref([])
    const warehouses = ref([])
    const categories = ref([])
    const materials = ref([])
    const materialLoading = ref(false)
    const currentAlert = ref({})
    const configScope = ref('warehouse')

    const stats = reactive({ pending: 0, lowStock: 0, overStock: 0, processed: 0 })
    const searchForm = reactive({ status: '', alert_type: '' })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    const configForm = reactive({ material_id: '', category_id: '', warehouse_id: '', min_quantity: 0, max_quantity: 1000, enabled: true })
    const processForm = reactive({ method: 'purchase', remark: '' })
    
    const loadData = async () => {
      loading.value = true
      try {
        const res = await inventoryAlertAPI.getAlertList({ ...searchForm, page: pagination.page, page_size: pagination.pageSize })
        tableData.value = res.data.list || []
        pagination.total = res.data.total || 0
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }
    
    const loadStats = async () => {
      try {
        const res = await inventoryAlertAPI.getStatistics()
        Object.assign(stats, res.data)
      } catch (error) { console.error(error) }
    }
    
    const loadWarehouses = async () => {
      try {
        const res = await warehouseAPI.list()
        warehouses.value = res.data.list || []
      } catch (error) { console.error(error) }
    }
    
    const searchMaterials = async (query) => {
      if (!query) { materials.value = []; return }
      materialLoading.value = true
      try {
        const res = await materialAPI.list({ keyword: query, page_size: 20 })
        materials.value = res.data?.list || []
      } catch (error) { console.error(error) }
      finally { materialLoading.value = false }
    }

    const loadCategories = async () => {
      try {
        const res = await materialAPI.getCategoryList()
        categories.value = res.data?.list || res.data || []
      } catch (error) { console.error(error) }
    }

    const handleConfig = () => {
      configScope.value = 'warehouse'
      Object.assign(configForm, { material_id: '', category_id: '', warehouse_id: '', min_quantity: 0, max_quantity: 1000, enabled: true })
      configVisible.value = true
    }

    const handleConfigSubmit = async () => {
      try {
        // 仅发送有值的字段
        const payload = {
          min_quantity: configForm.min_quantity,
          max_quantity: configForm.max_quantity,
          is_enabled: configForm.enabled,
          warehouse_id: configForm.warehouse_id || undefined,
          category_id: configForm.category_id || undefined,
          material_id: configForm.material_id || undefined,
        }
        await inventoryAlertAPI.createConfig(payload)
        ElMessage.success('保存成功')
        configVisible.value = false
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '保存失败')
      }
    }
    
    const handleProcess = (row) => {
      currentAlert.value = row
      Object.assign(processForm, { method: 'purchase', remark: '' })
      processVisible.value = true
    }
    
    const handleProcessSubmit = async () => {
      try {
        const alert = currentAlert.value

        // 生成采购计划：创建采购清单
        if (processForm.method === 'purchase') {
          const { purchaseAPI } = await import('@/api/services')
          await purchaseAPI.create({
            material_id: alert.material_id,
            warehouse_id: alert.warehouse_id,
            quantity: Math.max(alert.threshold_min || 1, alert.current_quantity ? alert.threshold_min - alert.current_quantity : 1),
            source_alert_id: alert.id,
            remark: processForm.remark || `从预警自动生成: ${alert.material_name}`
          })
          ElMessage.success('采购清单已生成，等待审批')
        } else {
          // 其他处理：仅处理预警
          const isResolved = processForm.method !== 'ignore'
          const methodLabel = { ignore: '已忽略', manual: '手动处理' }
          const remark = `[${methodLabel[processForm.method]}] ${processForm.remark || ''}`
          await inventoryAlertAPI.processAlert(alert.id, {
            resolved: isResolved,
            handle_remark: remark
          })
          ElMessage.success('处理成功')
        }

        processVisible.value = false
        loadData()
        loadStats()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '处理失败')
      }
    }
    
    const handleReset = () => {
      Object.assign(searchForm, { status: '', alert_type: '' })
      loadData()
    }
    
    onMounted(() => { loadData(); loadStats(); loadWarehouses(); loadCategories() })

    return {
      loading, configVisible, processVisible, tableData, warehouses, categories, materials,
      materialLoading, stats, searchForm, pagination, configForm, processForm, currentAlert, configScope,
      loadData, handleConfig, handleConfigSubmit, handleProcess, handleProcessSubmit, handleReset,
      searchMaterials
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.stats-row { margin-bottom: 20px; }
.stat-item { text-align: center; padding: 20px; background: #f5f7fa; border-radius: 4px; }
.stat-value { font-size: 28px; font-weight: 600; }
.stat-value.warning { color: #e6a23c; }
.stat-value.danger { color: #f56c6c; }
.stat-value.info { color: #409eff; }
.stat-value.success { color: #67c23a; }
.stat-label { font-size: 14px; color: #909399; margin-top: 5px; }
.search-form { margin-bottom: 20px; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
</style>