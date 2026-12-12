<template>
  <div class="warehouse-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>仓库列表</span>
          <div>
            <el-button @click="$router.push('/warehouse/material-distribution')">仓库分布图</el-button>
            <el-button type="primary" @click="handleAdd">新增仓库</el-button>
          </div>
        </div>
      </template>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="code" label="仓库编码" width="120" sortable />
        <el-table-column prop="name" label="仓库名称" min-width="150" sortable />
        <el-table-column prop="location" label="地址" min-width="200" sortable>
          <template #default="{ row }">{{ row.location || '-' }}</template>
        </el-table-column>
        <el-table-column prop="total_shelves" label="货架数" width="80" sortable />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="success" link @click="handleManageLocations(row)">库位管理</el-button>
            <el-button type="warning" link @click="handleDistribution">位置分布</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="仓库编码" prop="code">
          <el-input v-model="form.code" :disabled="isEdit" placeholder="请输入仓库编码" />
        </el-form-item>
        <el-form-item label="仓库名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入仓库名称" />
        </el-form-item>
        <el-form-item label="地址" prop="location">
          <el-input v-model="form.location" placeholder="请输入仓库地址" />
        </el-form-item>
        <el-form-item label="货架数量" prop="total_shelves">
          <el-input-number v-model="form.total_shelves" :min="1" :max="100" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { warehouseAPI } from '@/api/services'

export default {
  name: 'WarehouseList',
  setup() {
    const router = useRouter()
    const loading = ref(false)
    const tableData = ref([])
    const dialogVisible = ref(false)
    const dialogTitle = ref('新增仓库')
    const isEdit = ref(false)
    const formRef = ref()
    const form = reactive({ id: null, code: '', name: '', location: '', total_shelves: 4 })
    const rules = {
      code: [{ required: true, message: '请输入仓库编码', trigger: 'blur' }],
      name: [{ required: true, message: '请输入仓库名称', trigger: 'blur' }],
    }

    const loadData = async () => {
      loading.value = true
      try {
        const res = await warehouseAPI.list()
        tableData.value = res.data?.list || []
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }

    const handleAdd = () => {
      Object.assign(form, { id: null, code: '', name: '', location: '', total_shelves: 4 })
      isEdit.value = false
      dialogTitle.value = '新增仓库'
      dialogVisible.value = true
    }

    const handleEdit = (row) => {
      Object.assign(form, { id: row.id, code: row.code, name: row.name, location: row.location || '', total_shelves: row.total_shelves || 4 })
      isEdit.value = true
      dialogTitle.value = '编辑仓库'
      dialogVisible.value = true
    }

    const handleManageLocations = (row) => {
      router.push(`/warehouse/locations/${row.id}`)
    }
    const handleDistribution = () => {
      router.push("/warehouse/material-distribution")
    }

    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm('确定要删除该仓库吗？', '提示', { type: 'warning' })
        await warehouseAPI.delete(row.id)
        ElMessage.success('删除成功')
        loadData()
      } catch (error) { if (error !== 'cancel') console.error(error) }
    }

    const handleSubmit = async () => {
      try {
        await formRef.value.validate()
        if (isEdit.value) {
          await warehouseAPI.update(form.id, { code: form.code, name: form.name, location: form.location, total_shelves: form.total_shelves })
        } else {
          await warehouseAPI.create({ code: form.code, name: form.name, location: form.location, total_shelves: form.total_shelves })
        }
        ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
        dialogVisible.value = false
        loadData()
      } catch (error) { console.error(error) }
    }

    onMounted(() => { loadData() })
    return { loading, tableData, dialogVisible, dialogTitle, isEdit, formRef, form, rules, loadData, handleAdd, handleEdit, handleDelete, handleManageLocations, handleDistribution, handleSubmit }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
