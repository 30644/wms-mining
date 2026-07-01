<template>
  <div class="nc-sync">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">总同步</div>
            <div class="stat-value">{{ syncStats.total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">成功</div>
            <div class="stat-value success">{{ syncStats.success }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">失败</div>
            <div class="stat-value danger">{{ syncStats.failed }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-label">待重试</div>
            <div class="stat-value warning">{{ syncStats.pending + syncStats.retrying }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card>
      <template #header>
        <div class="card-header">
          <span>NC数据同步</span>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="数据类型">
          <el-select v-model="searchForm.data_type" placeholder="请选择" style="width: 150px" @change="loadData">
            <el-option label="全部" value="" />
            <el-option label="物料" value="material" />
            <el-option label="供应商" value="supplier" />
            <el-option label="客户" value="customer" />
            <el-option label="库存" value="inventory" />
          </el-select>
        </el-form-item>
        <el-form-item label="同步状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option label="成功" value="success" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">查询</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="data_type" label="数据类型" width="100" sortable :filters="[{text:'物料',value:'material'},{text:'供应商',value:'supplier'},{text:'客户',value:'customer'},{text:'库存',value:'inventory'}]" filter-placement="bottom">
          <template #default="{ row }">{{ getDataTypeName(row.data_type) }}</template>
        </el-table-column>
        <el-table-column prop="nc_code" label="NC编码" width="120" sortable />
        <el-table-column prop="name" label="名称" min-width="150" sortable />
        <el-table-column prop="sync_time" label="同步时间" width="160" sortable />
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'成功',value:'success'},{text:'失败',value:'failed'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">{{ row.status === 'success' ? '成功' : '失败' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="error_msg" label="错误信息" min-width="150" sortable />
      </el-table>
      <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="pagination.total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next, jumper" @size-change="loadData" @current-change="loadData" />
    </el-card>
    <el-card class="sync-config">
      <template #header><span>NC连接配置</span></template>
      <el-form :model="configForm" label-width="130px" v-loading="configLoading">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="NC接口地址">
              <el-input v-model="configForm.nc_url" placeholder="http://localhost:8080/nc-api" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="API Token">
              <el-input v-model="configForm.api_token" placeholder="NC认证Token" show-password />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="超时(秒)">
              <el-input-number v-model="configForm.timeout" :min="1" :max="120" style="width:100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="最大重试">
              <el-input-number v-model="configForm.max_retry" :min="0" :max="10" style="width:100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="自动同步">
              <el-switch v-model="configForm.auto_sync" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item>
          <el-button type="primary" @click="handleSaveConfig" :loading="saving">保存配置</el-button>
          <el-button type="success" @click="handleManualSync">立即同步</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { ncAPI } from '@/api/services'
import service from '@/api/services'

export default {
  name: 'NCSync',
  setup() {
    const loading = ref(false)
    const configLoading = ref(false)
    const saving = ref(false)
    const tableData = ref([])
    const searchForm = reactive({ data_type: '', status: '' })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    const configForm = reactive({ nc_url: '', api_token: '', timeout: 30, max_retry: 3, auto_sync: false })
    const syncStats = reactive({ total: 0, success: 0, failed: 0, pending: 0, retrying: 0 })

    const getDataTypeName = (type) => ({ material: '物料', supplier: '供应商', customer: '客户', inventory: '库存', transfer: '调拨', scrap: '报废', return: '退货' }[type] || type)
    const loadStats = async () => {
      try {
        const res = await ncAPI.getSyncStats()
        Object.assign(syncStats, res.data || {})
      } catch (error) { console.error(error) }
    }
    const loadData = async () => {
      loading.value = true
      try {
        const res = await ncAPI.list({ ...searchForm, page: pagination.page, page_size: pagination.pageSize })
        tableData.value = res.data.list || []
        pagination.total = res.data.total || 0
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }
    const loadConfig = async () => {
      configLoading.value = true
      try {
        const res = await service.get('/api/nc-config')
        if (res.code === 0) Object.assign(configForm, res.data)
      } catch (e) { console.error(e) }
      finally { configLoading.value = false }
    }
    const handleSaveConfig = async () => {
      saving.value = true
      try {
        await service.put('/api/nc-config', { nc_url: configForm.nc_url, api_token: configForm.api_token, timeout: configForm.timeout, max_retry: configForm.max_retry })
        ElMessage.success('NC配置已保存')
      } catch (e) {
        ElMessage.error(e?.message || '保存失败')
      } finally { saving.value = false }
    }
    const handleManualSync = async () => { await ncAPI.sync(); ElMessage.success('同步任务已启动'); loadData() }

    onMounted(() => { loadData(); loadStats(); loadConfig() })
    return { loading, configLoading, saving, tableData, searchForm, pagination, configForm, syncStats, getDataTypeName, loadData, handleSaveConfig, handleManualSync }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
.sync-config { margin-top: 20px; }
.stats-row { margin-bottom: 20px; }
.stat-card { text-align: center; padding: 10px 0; }
.stat-label { font-size: 14px; color: #909399; margin-bottom: 8px; }
.stat-value { font-size: 32px; font-weight: 700; color: #303133; }
.stat-value.success { color: #67c23a; }
.stat-value.danger { color: #f56c6c; }
.stat-value.warning { color: #e6a23c; }
</style>