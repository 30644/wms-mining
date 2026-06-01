<template>
  <div class="department-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>部门管理</span>
          <div class="header-actions">
            <el-button size="small" @click="expandAll = !expandAll">{{ expandAll ? '折叠全部' : '展开全部' }}</el-button>
            <el-button type="primary" @click="handleAdd">新增部门</el-button>
          </div>
        </div>
      </template>

      <!-- 搜索栏 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="部门名称">
          <el-input v-model="searchForm.name" placeholder="请输入" clearable style="width:160px" @keyup.enter="loadData" />
        </el-form-item>
        <el-form-item label="部门编码">
          <el-input v-model="searchForm.code" placeholder="请输入" clearable style="width:160px" @keyup.enter="loadData" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width:100px">
            <el-option label="启用" value="active" />
            <el-option label="禁用" value="inactive" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleResetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <!-- 部门树表 -->
      <el-table
        ref="tableRef"
        :data="tableData"
        row-key="id"
        :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
        :default-expand-all="expandAll"
        border
        v-loading="loading"
        highlight-current-row
      >
        <el-table-column prop="name" label="部门名称" min-width="180" sortable>
          <template #default="{ row }">
            <span :class="{ 'text-disabled': row.status === 'inactive' }">{{ row.name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="code" label="部门编码" width="130" sortable>
          <template #default="{ row }">
            <span :class="{ 'text-disabled': row.status === 'inactive' }">{{ row.code }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="leader" label="负责人" width="100" sortable>
          <template #default="{ row }">
            <span :class="{ 'text-disabled': row.status === 'inactive' }">{{ row.leader || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="联系电话" width="130" sortable>
          <template #default="{ row }">
            <span :class="{ 'text-disabled': row.status === 'inactive' }">{{ row.phone || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-switch
              :model-value="row.status === 'active'"
              :loading="row._toggling"
              size="small"
              @change="handleToggleStatus(row)"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="primary" link @click="handleAddChild(row)">添加子部门</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="520px" :close-on-click-modal="false">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="上级部门" v-if="parentInfo">
          <el-tag type="info" closable @close="removeParent">
            {{ parentInfo }}
          </el-tag>
        </el-form-item>
        <el-form-item v-else label="上级部门">
          <span class="form-tip">（顶级部门）</span>
        </el-form-item>
        <el-form-item label="部门名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入部门名称" maxlength="50" />
        </el-form-item>
        <el-form-item label="部门编码" prop="code">
          <el-input v-model="form.code" placeholder="请输入部门编码" maxlength="30" :disabled="isEdit" />
          <div class="form-hint">编码一旦创建不可修改</div>
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="负责人">
              <el-input v-model="form.leader" placeholder="请输入负责人" maxlength="20" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系电话">
              <el-input v-model="form.phone" placeholder="请输入联系电话" maxlength="20" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort" :min="0" :max="999" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio label="active">启用</el-radio>
            <el-radio label="inactive">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { departmentAPI } from '@/api/services'

export default {
  name: 'DepartmentList',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const tableRef = ref(null)
    const expandAll = ref(true)
    const searchForm = reactive({ name: '', code: '', status: '' })
    const dialogVisible = ref(false)
    const dialogTitle = ref('')
    const isEdit = ref(false)
    const formRef = ref(null)
    const submitLoading = ref(false)
    const parentInfo = ref('')

    const form = reactive({
      id: null,
      parent_id: null,
      name: '',
      code: '',
      leader: '',
      phone: '',
      sort: 0,
      status: 'active',
    })

    const rules = {
      name: [
        { required: true, message: '请输入部门名称', trigger: 'blur' },
        { max: 50, message: '部门名称不超过50个字符', trigger: 'blur' },
      ],
      code: [
        { required: true, message: '请输入部门编码', trigger: 'blur' },
        { max: 30, message: '部门编码不超过30个字符', trigger: 'blur' },
      ],
    }

    const loadData = async () => {
      loading.value = true
      try {
        const params = {}
        if (searchForm.name) params.name = searchForm.name
        if (searchForm.code) params.code = searchForm.code
        if (searchForm.status) params.status = searchForm.status
        const res = await departmentAPI.list(params)
        tableData.value = res.data.list || []
      } catch (error) {
        ElMessage.error(error?.message || '加载部门列表失败')
      } finally {
        loading.value = false
      }
    }

    const handleResetSearch = () => {
      Object.assign(searchForm, { name: '', code: '', status: '' })
      loadData()
    }

    const resetForm = () => {
      Object.assign(form, {
        id: null, parent_id: null, name: '', code: '',
        leader: '', phone: '', sort: 0, status: 'active',
      })
      parentInfo.value = ''
      isEdit.value = false
    }

    const handleAdd = () => {
      resetForm()
      dialogTitle.value = '新增部门'
      dialogVisible.value = true
    }

    const handleAddChild = (row) => {
      resetForm()
      form.parent_id = row.id
      parentInfo.value = row.name
      dialogTitle.value = `添加子部门 - ${row.name}`
      dialogVisible.value = true
    }

    const removeParent = () => {
      form.parent_id = null
      parentInfo.value = ''
    }

    const handleEdit = (row) => {
      isEdit.value = true
      dialogTitle.value = '编辑部门'
      Object.assign(form, {
        id: row.id,
        parent_id: row.parent_id,
        name: row.name,
        code: row.code,
        leader: row.leader || '',
        phone: row.phone || '',
        sort: row.sort ?? 0,
        status: row.status || 'active',
      })
      parentInfo.value = row.parent_name || ''
      dialogVisible.value = true
    }

    const handleToggleStatus = async (row) => {
      const newStatus = row.status === 'active' ? 'inactive' : 'active'
      const label = newStatus === 'active' ? '启用' : '禁用'
      try {
        row._toggling = true
        await departmentAPI.update(row.id, { status: newStatus })
        ElMessage.success(`${label}成功`)
        loadData()
      } catch (error) {
        ElMessage.error(error?.message || `${label}失败`)
      } finally {
        row._toggling = false
      }
    }

    const handleDelete = async (row) => {
      const hasChildren = row.children && row.children.length > 0
      let message = `确定要删除部门"${row.name}"吗？`
      if (hasChildren) {
        message = `部门"${row.name}"下有 ${row.children.length} 个子部门，删除后子部门将无法访问，确定删除吗？`
      }
      try {
        await ElMessageBox.confirm(message, '确认删除', {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning',
        })
        await departmentAPI.delete(row.id)
        ElMessage.success(`部门"${row.name}"已删除`)
        loadData()
      } catch (error) {
        if (error && error !== 'cancel') {
          const msg = error?.response?.data?.detail || error?.message || '删除失败'
          if (msg.includes('子部门') || msg.includes('子节点')) {
            ElMessage.warning(msg)
          } else {
            ElMessage.error(msg)
          }
        }
      }
    }

    const handleSubmit = async () => {
      const valid = await formRef.value.validate().catch(() => false)
      if (!valid) return
      submitLoading.value = true
      try {
        if (isEdit.value) {
          const updateData = {}
          if (form.name) updateData.name = form.name
          if (form.code) updateData.code = form.code
          updateData.leader = form.leader || null
          updateData.phone = form.phone || null
          updateData.sort = form.sort
          updateData.status = form.status
          await departmentAPI.update(form.id, updateData)
          ElMessage.success('更新成功')
        } else {
          await departmentAPI.create({
            parent_id: form.parent_id || null,
            name: form.name,
            code: form.code,
            leader: form.leader || null,
            phone: form.phone || null,
            sort: form.sort || 0,
            status: form.status || 'active',
          })
          ElMessage.success('创建成功')
        }
        dialogVisible.value = false
        loadData()
      } catch (error) {
        const msg = error?.response?.data?.detail || error?.message || '操作失败'
        ElMessage.error(msg)
      } finally {
        submitLoading.value = false
      }
    }

    onMounted(() => { loadData() })

    return {
      loading, tableData, tableRef, expandAll, searchForm,
      dialogVisible, dialogTitle, isEdit, formRef, form, rules,
      parentInfo, submitLoading,
      loadData, handleResetSearch,
      handleAdd, handleAddChild, removeParent, handleEdit,
      handleToggleStatus, handleDelete, handleSubmit,
    }
  },
}
</script>

<style scoped>
.department-list { padding: 16px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.header-actions { display: flex; gap: 8px; }
.search-form { margin-bottom: 16px; padding-bottom: 16px; border-bottom: 1px solid #ebeef5; }
.text-disabled { color: #c0c4cc; }
.form-tip { font-size: 12px; color: #909399; }
.form-hint { font-size: 12px; color: #c0c4cc; line-height: 1; margin-top: 4px; }
</style>
