<template>
  <div class="user-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>用户管理</span>
          <el-button type="primary" @click="handleAdd">新增用户</el-button>
        </div>
      </template>
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="用户名">
          <el-input v-model="searchForm.username" placeholder="请输入用户名" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.is_active" placeholder="请选择" clearable style="width: 150px" @change="loadData">
            <el-option label="启用" :value="true" />
            <el-option label="禁用" :value="false" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="username" label="用户名" width="120" sortable />
        <el-table-column prop="real_name" label="姓名" width="100" sortable />
        <el-table-column prop="department" label="部门" width="120" sortable />
        <el-table-column prop="phone" label="手机号" width="120" sortable />
        <el-table-column prop="email" label="邮箱" width="180" sortable />
        <el-table-column label="角色" width="100" sortable prop="role">
          <template #default="{ row }">{{ roleNameMap[row.role] || row.role }}</template>
        </el-table-column>
        <el-table-column label="状态" width="80" sortable prop="is_active">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">{{ row.is_active ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="160" sortable prop="created_at">
          <template #default="{ row }">{{ row.created_at?.substring(0, 10) || '-' }}</template>
        </el-table-column>
        <el-table-column label="最后登录" width="160" sortable prop="last_login_at">
          <template #default="{ row }">{{ row.last_login_at?.substring(0, 16) || '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button v-if="row.is_active" type="danger" link @click="handleDisable(row)">禁用</el-button>
            <el-button v-else type="success" link @click="handleEnable(row)">启用</el-button>
            <el-button type="warning" link @click="handleResetPwd(row)">重置密码</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination v-model:current-page="pagination.page" v-model:page-size="pagination.pageSize" :total="pagination.total" :page-sizes="[10, 20, 50]" layout="total, sizes, prev, pager, next, jumper" @size-change="loadData" @current-change="loadData" />
    </el-card>
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="用户名" prop="username" v-if="!isEdit">
          <el-input v-model="form.username" />
        </el-form-item>
        <el-form-item label="密码" prop="password" v-if="!isEdit">
          <div style="display:flex;gap:8px">
            <el-input v-model="form.password" type="password" show-password style="flex:1" />
            <el-button @click="generatePassword" type="primary" plain>生成密码</el-button>
          </div>
          <div class="password-hint">密码需至少8位，包含大写字母、小写字母和数字</div>
        </el-form-item>
        <el-form-item label="姓名" prop="real_name">
          <el-input v-model="form.real_name" />
        </el-form-item>
        <el-form-item label="部门" prop="department">
          <el-select v-model="form.department" placeholder="请选择部门" filterable clearable style="width:100%">
            <el-option v-for="d in deptList" :key="d" :label="d" :value="d" />
          </el-select>
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="form.role" placeholder="请选择角色" style="width: 100%">
            <el-option v-for="item in roleList" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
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
import { userAPI, departmentAPI } from '@/api/services'

const ROLE_NAME_MAP = {
  super_admin: '超级管理员',
  employee: '车间员工',
  team_leader: '车间班长',
  department_leader: '部门领导',
  warehouse_manager: '库管领导',
  warehouse_operator: '库管',
  finance: '财务',
  procurement_officer: '采购员',
  receiving_inspector: '到货审核员',
  technical_officer: '技术员',
  requester: '申请人',
  approver: '审批人',
  viewer: '查看员',
}

export default {
  name: 'UserList',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const searchForm = reactive({ username: '', is_active: null })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    const dialogVisible = ref(false)
    const dialogTitle = ref('新增用户')
    const isEdit = ref(false)
    const formRef = ref()
    const roleList = ref([])
    const deptList = ref([])
    const roleNameMap = ROLE_NAME_MAP
    const form = reactive({ id: '', username: '', password: '', real_name: '', phone: '', email: '', department: '', role: '' })
    const rules = {
      username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 8, message: '密码至少8位', trigger: 'blur' },
        {
          validator: (_rule, value, callback) => {
            if (!value) return callback()
            if (!/[A-Z]/.test(value)) return callback(new Error('密码需包含至少一个大写字母'))
            if (!/[a-z]/.test(value)) return callback(new Error('密码需包含至少一个小写字母'))
            if (!/[0-9]/.test(value)) return callback(new Error('密码需包含至少一个数字'))
            callback()
          }, trigger: 'blur'
        },
      ],
      real_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
      department: [{ required: true, message: '请输入部门', trigger: 'blur' }],
      role: [{ required: true, message: '请选择角色', trigger: 'change' }],
    }

    const loadData = async () => {
      loading.value = true
      try {
        const params = { page: pagination.page, page_size: pagination.pageSize }
        if (searchForm.username) params.username = searchForm.username
        if (searchForm.is_active !== null && searchForm.is_active !== '') params.is_active = searchForm.is_active
        const res = await userAPI.list(params)
        tableData.value = res.data.list || []
        pagination.total = res.data.total || 0
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }

    const loadRole = async () => {
      try {
        const res = await userAPI.getRoles()
        roleList.value = (res.data || []).map(item => ({
          value: item.role,
          label: ROLE_NAME_MAP[item.role] || item.role,
        }))
      } catch (error) { console.error('load role error:', error) }
    }

    const loadDepartments = async () => {
      try {
        const res = await departmentAPI.list()
        deptList.value = (res.data?.list || []).map(d => d.name || d.department_name || '')
      } catch (e) { console.error('load dept error:', e) }
    }

    const generatePassword = () => {
      const upper = 'ABCDEFGHJKLMNPQRSTUVWXYZ'
      const lower = 'abcdefghijkmnpqrstuvwxyz'
      const digits = '23456789'
      const all = upper + lower + digits
      let pwd = ''
      pwd += upper[Math.floor(Math.random() * upper.length)]
      pwd += lower[Math.floor(Math.random() * lower.length)]
      pwd += digits[Math.floor(Math.random() * digits.length)]
      for (let i = 3; i < 12; i++) pwd += all[Math.floor(Math.random() * all.length)]
      // shuffle
      pwd = pwd.split('').sort(() => Math.random() - 0.5).join('')
      form.password = pwd
      ElMessage.success('密码已生成: ' + pwd)
    }

    const handleAdd = () => {
      Object.assign(form, { id: '', username: '', password: '', real_name: '', phone: '', email: '', department: '', role: '' })
      isEdit.value = false
      dialogTitle.value = '新增用户'
      dialogVisible.value = true
    }

    const handleEdit = (row) => {
      Object.assign(form, {
        id: row.id, username: row.username, real_name: row.real_name,
        phone: row.phone || '', email: row.email || '', department: row.department, role: row.role, password: '',
      })
      isEdit.value = true
      dialogTitle.value = '编辑用户'
      dialogVisible.value = true
    }

    const handleDisable = async (row) => {
      try {
        await ElMessageBox.confirm('确定禁用该用户吗？', '提示', { type: 'warning' })
        await userAPI.disable(row.id)
        ElMessage.success('已禁用')
        loadData()
      } catch (error) { if (error !== 'cancel') console.error(error) }
    }

    const handleEnable = async (row) => {
      try {
        await userAPI.enable(row.id)
        ElMessage.success('已启用')
        loadData()
      } catch (error) { console.error(error) }
    }

    const handleResetPwd = async (row) => {
      try {
        await ElMessageBox.confirm('确定重置该用户密码为 Wms@123456 吗？', '提示', { type: 'warning' })
        await userAPI.resetPwd(row.id, { new_password: 'Wms@123456' })
        ElMessage.success('密码已重置为 Wms@123456')
      } catch (error) { if (error !== 'cancel') console.error(error) }
    }

    const handleSubmit = async () => {
      try {
        const valid = await formRef.value.validate()
        if (!valid) {
          ElMessage.warning('请检查表单中的错误提示')
          return
        }
        if (isEdit.value) {
          await userAPI.update({ id: form.id, real_name: form.real_name, department: form.department, role: form.role, email: form.email, phone: form.phone })
        } else {
          await userAPI.create({
            username: form.username, password: form.password,
            real_name: form.real_name, department: form.department, role: form.role,
            email: form.email, phone: form.phone,
          })
        }
        ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
        dialogVisible.value = false
        loadData()
      } catch (error) {
        if (error?.response?.data?.detail) {
          const detail = error.response.data.detail
          ElMessage.error(Array.isArray(detail) ? detail.join('; ') : detail)
        } else if (error?.message) {
          ElMessage.error(error.message)
        }
      }
    }

    const handleReset = () => { Object.assign(searchForm, { username: '', is_active: null }); loadData() }

    onMounted(() => { loadData(); loadRole(); loadDepartments() })
    return {
      loading, tableData, searchForm, pagination, dialogVisible, dialogTitle, isEdit, formRef,
      form, rules, roleList, deptList, roleNameMap, loadData, handleAdd, handleEdit,
      handleDisable, handleEnable, handleResetPwd, handleSubmit, handleReset,
      generatePassword,
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
.password-hint { font-size: 12px; color: #909399; line-height: 1.4; margin-top: 4px; }
</style>
