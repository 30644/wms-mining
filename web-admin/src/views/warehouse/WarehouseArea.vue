<template>
  <div class="warehouse-area">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库区管理</span>
          <el-button type="primary" @click="handleAdd">新增库区</el-button>
        </div>
      </template>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="area_code" label="库区编码" width="120" sortable />
        <el-table-column prop="area_name" label="库区名称" min-width="150" sortable />
        <el-table-column prop="warehouse_name" label="所属仓库" width="120" sortable />
        <el-table-column prop="area_type" label="库区类型" width="100" sortable />
        <el-table-column prop="capacity" label="容量" width="100" sortable />
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'启用',value:'active'},{text:'停用',value:'inactive'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { warehouseAPI } from '@/api/services'

export default {
  name: 'WarehouseArea',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    
    const loadData = async () => {
      loading.value = true
      try {
        const res = await warehouseAPI.list()
        tableData.value = res.data.list || []
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }
    
    const handleAdd = () => { ElMessage.info('新增库区功能开发中') }
    const handleEdit = (row) => { ElMessage.info('编辑库区功能开发中') }
    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm('确定要删除该库区吗？', '提示', { type: 'warning' })
        await warehouseAPI.deleteArea(row.id)
        ElMessage.success('删除成功')
        loadData()
      } catch (error) { if (error !== 'cancel') console.error(error) }
    }
    
    onMounted(() => { loadData() })
    return { loading, tableData, handleAdd, handleEdit, handleDelete }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>