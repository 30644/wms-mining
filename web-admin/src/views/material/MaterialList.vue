<template>
  <div class="material-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>物料列表</span>
          <div class="header-actions">
            <el-button type="primary" @click="handleAdd">新增物料</el-button>
            <input ref="importFileRef" type="file" accept=".csv" style="display:none" @change="onImportFileChange" />
            <el-button @click="$refs.importFileRef.click()">导入</el-button>
            <el-button @click="handleExport">导出</el-button>
          </div>
        </div>
      </template>
      
      <!-- 搜索区域 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="物料编码">
          <el-input v-model="searchForm.material_code" placeholder="请输入物料编码" clearable />
        </el-form-item>
        <el-form-item label="物料名称">
          <el-input v-model="searchForm.material_name" placeholder="请输入物料名称" clearable />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="searchForm.category_id" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      
      <CrudTable
        :data="tableData"
        :loading="loading"
        :total="pagination.total"
        :page="pagination.page"
        :page-size="pagination.pageSize"
        show-index
        @update:page="pagination.page = $event; loadData()"
        @update:page-size="pagination.pageSize = $event; loadData()"
      >
        <el-table-column prop="code" label="物料编码" width="120" show-overflow-tooltip sortable />
        <el-table-column prop="name" label="物料名称" min-width="150" show-overflow-tooltip sortable />
        <el-table-column prop="category_name" label="分类" width="90" align="center" sortable />
        <el-table-column prop="specification" label="规格型号" width="120" show-overflow-tooltip sortable />
        <el-table-column prop="unit" label="单位" width="60" align="center" sortable />
        <el-table-column prop="unit_price" label="单价" width="95" align="right" sortable>
          <template #default="{ row }">
            ¥{{ row.unit_price?.toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column prop="unit_volume" label="单件体积" width="90" align="center" sortable>
          <template #default="{ row }">
            {{ row.unit_volume ?? '-' }} {{ row.volume_unit || 'm³' }}
          </template>
        </el-table-column>
        <el-table-column prop="safety_stock" label="安全库存" width="80" align="center" sortable />
        <el-table-column prop="is_active" label="状态" width="72" align="center" sortable :filters="[{text:'启用',value:true},{text:'停用',value:false}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="row.is_active !== false ? 'success' : 'info'" size="small" effect="plain" round>
              {{ row.is_active !== false ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" fixed="right" align="center">
          <template #default="{ row }">
            <div class="action-btns">
              <el-button type="primary" link size="small" @click="handleEdit(row)">编辑</el-button>
              <span class="action-divider"></span>
              <el-button type="danger" link size="small" @click="handleDelete(row)">删除</el-button>
            </div>
          </template>
        </el-table-column>
      </CrudTable>
    </el-card>
    
    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="物料编码" prop="code">
          <el-input v-model="form.code" :disabled="!!form.id" />
        </el-form-item>
        <el-form-item label="物料名称" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="分类" prop="category_id">
          <el-select v-model="form.category_id" placeholder="请选择">
            <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="规格型号" prop="specification">
          <el-input v-model="form.specification" />
        </el-form-item>
        <el-form-item label="单位" prop="unit">
          <el-input v-model="form.unit" />
        </el-form-item>
        <el-form-item label="单价" prop="unit_price">
          <el-input-number v-model="form.unit_price" :min="0" :precision="2" />
        </el-form-item>
        <el-form-item label="安全库存" prop="safety_stock">
          <el-input-number v-model="form.safety_stock" :min="0" />
        </el-form-item>
        <el-form-item label="单件体积" prop="unit_volume">
          <el-input-number v-model="form.unit_volume" :min="0" :precision="4" :step="0.001" style="width: 160px" />
          <el-select v-model="form.volume_unit" style="width: 80px; margin-left: 8px">
            <el-option label="m³" value="m³" />
            <el-option label="L" value="L" />
            <el-option label="cm³" value="cm³" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.is_active">
            <el-radio :label="true">启用</el-radio>
            <el-radio :label="false">停用</el-radio>
          </el-radio-group>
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
import { ElMessage, ElMessageBox } from 'element-plus'
import { materialAPI } from '@/api/services'
import CrudTable from '@/components/CrudTable.vue'

export default {
  name: 'MaterialList',
  components: { CrudTable },
  setup() {
    const loading = ref(false)
    const dialogVisible = ref(false)
    const dialogTitle = ref('新增物料')
    const formRef = ref(null)
    const tableData = ref([])
    const categories = ref([])
    
    const searchForm = reactive({
      material_code: '',
      material_name: '',
      category_id: ''
    })
    
    const pagination = reactive({
      page: 1,
      pageSize: 20,
      total: 0
    })
    
    const form = reactive({
      id: null,
      code: '',
      name: '',
      category_id: '',
      specification: '',
      unit: '',
      unit_price: 0,
      safety_stock: 0,
      unit_volume: 0.001,
      volume_unit: 'm³',
      is_active: true
    })

    const rules = {
      code: [{ required: true, message: '请输入物料编码', trigger: 'blur' }],
      name: [{ required: true, message: '请输入物料名称', trigger: 'blur' }],
      category_id: [{ required: true, message: '请选择分类', trigger: 'change' }],
      unit: [{ required: true, message: '请输入单位', trigger: 'blur' }]
    }
    
    const loadData = async () => {
      loading.value = true
      try {
        const params = {
          page: pagination.page,
          page_size: pagination.pageSize
        }
        if (searchForm.category_id) params.category_id = searchForm.category_id
        if (searchForm.material_code || searchForm.material_name) {
          params.search = (searchForm.material_code + ' ' + searchForm.material_name).trim()
        }
        const res = await materialAPI.list(params)
        tableData.value = res.data.list || []
        pagination.total = res.data.total || 0
      } catch (error) {
        console.error('加载失败:', error)
      } finally {
        loading.value = false
      }
    }
    
    const loadCategories = async () => {
      try {
        const res = await materialAPI.getCategories()
        categories.value = res.data || []
      } catch (error) {
        console.error('加载分类失败:', error)
      }
    }
    
    const handleAdd = () => {
      dialogTitle.value = '新增物料'
      Object.assign(form, {
        id: null,
        code: '',
        name: '',
        category_id: '',
        specification: '',
        unit: '',
        unit_price: 0,
        safety_stock: 0,
        unit_volume: 0.001,
        volume_unit: 'm³',
        is_active: true
      })
      dialogVisible.value = true
    }
    
    const handleEdit = (row) => {
      dialogTitle.value = '编辑物料'
      Object.assign(form, row)
      dialogVisible.value = true
    }
    
    const handleDelete = async (row) => {
      try {
        await ElMessageBox.confirm('确定要删除该物料吗？', '提示', { type: 'warning' })
        await materialAPI.delete(row.id)
        ElMessage.success('删除成功')
        loadData()
      } catch (error) {
        if (error !== 'cancel') {
          const msg = error?.response?.data?.detail || error?.response?.data?.message || error?.message || '删除失败'
          ElMessage.error(msg)
        }
      }
    }
    
    const handleSubmit = async () => {
      if (!formRef.value) return
      await formRef.value.validate(async (valid) => {
        if (valid) {
          try {
            if (form.id) {
              await materialAPI.update(form.id, form)
              ElMessage.success('更新成功')
            } else {
              await materialAPI.create(form)
              ElMessage.success('创建成功')
            }
            dialogVisible.value = false
            loadData()
          } catch (error) {
            const msg = error?.response?.data?.detail || error?.response?.data?.message || error?.message || '操作失败'
            ElMessage.error(msg)
          }
        }
      })
    }
    
    const handleReset = () => {
      Object.assign(searchForm, { material_code: '', material_name: '', category_id: '' })
      loadData()
    }
    
    const onImportFileChange = async (e) => {
      const file = e.target.files?.[0]
      if (!file) return
      if (!file.name.endsWith('.csv')) {
        ElMessage.error('请上传CSV文件')
        return
      }
      try {
        const formData = new FormData()
        formData.append('file', file)
        const res = await materialAPI.importExcel(formData)
        ElMessage.success(res.message || `成功导入 ${res.data?.imported || 0} 条`)
        loadData()
      } catch (error) {
        const msg = error?.response?.data?.detail || error?.message || '导入失败'
        ElMessage.error(msg)
      } finally {
        e.target.value = ''
      }
    }

    const handleExport = async () => {
      try {
        const params = {
          search: searchForm.material_name || searchForm.material_code || undefined,
          category_id: searchForm.category_id || undefined
        }
        const res = await materialAPI.exportExcel(params)
        const blob = new Blob([res], { type: 'application/vnd.ms-excel' })
        const url = window.URL.createObjectURL(blob)
        const link = document.createElement('a')
        link.href = url
        link.download = '物料列表.xls'
        link.click()
        window.URL.revokeObjectURL(url)
        ElMessage.success('导出成功')
      } catch (error) {
        ElMessage.error(error?.message || '导出失败')
      }
    }
    
    onMounted(() => {
      loadData()
      loadCategories()
    })
    
    return {
      loading,
      dialogVisible,
      dialogTitle,
      formRef,
      tableData,
      categories,
      searchForm,
      pagination,
      form,
      rules,
      loadData,
      handleAdd,
      handleEdit,
      handleDelete,
      handleSubmit,
      handleReset,
      onImportFileChange,
      handleExport,
    }
  }
}
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 10px;
}

</style>