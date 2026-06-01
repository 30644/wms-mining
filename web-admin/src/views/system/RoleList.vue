<template>
  <div class="role-list">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>角色管理</span>
          <el-button type="primary" @click="handleCreate">新增角色</el-button>
        </div>
      </template>
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="role" label="角色编码" width="150" sortable />
        <el-table-column label="角色名称" width="150" sortable>
          <template #default="{ row }">
            {{ row.display_name || roleNameMap[row.role] || row.role }}
          </template>
        </el-table-column>
        <el-table-column label="角色描述" min-width="200">
          <template #default="{ row }">
            <span class="desc-text">{{ row.description || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="权限" width="70" align="center">
          <template #default="{ row }">
            <el-tag>{{ row.permissions?.length || 0 }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="内置" width="70" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.is_system" type="success" size="small">是</el-tag>
            <el-tag v-else type="info" size="small">否</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button v-if="!row.is_system" type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 创建/编辑角色对话框（含权限设置） -->
    <el-dialog v-model="formDialogVisible" :title="formDialogTitle" width="780px">
      <el-form :model="form" label-position="top" v-loading="formLoading">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="角色编码" :required="!isEditMode">
              <el-input
                v-if="!isEditMode"
                v-model="form.role"
                placeholder="英文字母、数字、下划线"
                :maxlength="30"
              />
              <el-input v-else :model-value="form.role" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="角色名称" required>
              <el-input
                v-model="form.display_name"
                placeholder="如：质检员"
                :maxlength="50"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="角色描述">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="2"
            :maxlength="200"
            placeholder="描述该角色的用途和权限范围"
          />
        </el-form-item>
        <el-divider>权限设置</el-divider>
        <el-checkbox
          :indeterminate="formIsIndeterminate"
          v-model="formCheckAll"
          @change="onFormCheckAllChange"
          style="margin-bottom:12px"
        >全选</el-checkbox>
        <div v-if="allPermissions.length > 0" style="max-height:400px; overflow-y:auto">
          <div v-for="group in permissionGroups" :key="group.category" style="margin-bottom:18px; border:1px solid #ebeef5; border-radius:6px; padding:12px;">
            <div class="group-header">
              <el-checkbox
                :indeterminate="getGroupIndeterminate(group.category)"
                :model-value="getGroupChecked(group.category)"
                @change="(val) => onGroupCheckAllChange(group.category, val)"
              >
                <span class="group-title">{{ group.label }}</span>
                <span class="group-count">（{{ countGroupSelected(group.category) }}/{{ group.permissions.length }}）</span>
              </el-checkbox>
            </div>
            <div class="perm-grid">
              <el-checkbox
                v-for="perm in group.permissions"
                :key="perm.key"
                v-model="form.permissions"
                :label="perm.key"
                :value="perm.key"
              >{{ perm.label }}</el-checkbox>
            </div>
          </div>
        </div>
        <el-empty v-else description="暂无权限数据" />
      </el-form>
      <template #footer>
        <el-button @click="formDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="onFormSubmit" :loading="formSubmitLoading">
          {{ isEditMode ? '保存' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { roleAPI } from '@/api/services'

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
  electrical_inspector: '电气验收员',
  mechanical_inspector: '机械验收员',
  logistics_inspector: '后勤验收员',
}

const CATEGORY_LABELS = {
  material: '物资管理',
  warehouse: '仓库管理',
  inbound: '入库管理',
  outbound: '出库管理',
  inventory: '库存管理',
  inventory_check: '库存盘点',
  inventory_alert: '库存预警',
  inventory_ledger: '库存台账',
  transfer: '调拨管理',
  scrap: '报废管理',
  return: '退货管理',
  request: '需求申请',
  approval: '审批中心',
  supplier: '供应商管理',
  nc: 'NC同步',
  report: '报表管理',
  user: '用户管理',
  role: '角色管理',
  purchase: '采购清单',
  notification: '消息通知',
  log: '系统日志',
  department: '部门人员',
  employee: '人员管理',
  procurement: '采购管理',
}

const PERM_LABEL_MAP = {
  'material:create': '创建物资档案',
  'material:update': '修改物资档案',
  'material:delete': '删除物资档案',
  'material:view': '查看物资档案',
  'warehouse:create': '创建仓库',
  'warehouse:update': '修改仓库',
  'warehouse:delete': '删除仓库',
  'warehouse:list': '查看仓库列表',
  'inbound:create': '创建入库单',
  'inbound:update': '修改入库单',
  'inbound:delete': '删除入库单',
  'inbound:list': '查看入库单列表',
  'inbound:detail': '查看入库单详情',
  'inbound:approve': '审批入库单',
  'inbound:execute': '执行入库',
  'inbound:cancel': '作废入库单',
  'inbound:view': '查看入库单',
  'inbound:review_procurement': '采购审核入库',
  'inbound:review_technical': '技术审核入库',
  'inbound:confirm': '确认入库',
  'outbound:create': '创建出库单',
  'outbound:update': '修改出库单',
  'outbound:delete': '删除出库单',
  'outbound:list': '查看出库单列表',
  'outbound:detail': '查看出库单详情',
  'outbound:approve': '审批出库单',
  'outbound:execute': '执行出库',
  'outbound:cancel': '作废出库单',
  'outbound:view': '查看出库单',
  'inventory:view': '查看库存',
  'inventory:query': '查询库存',
  'inventory:adjust': '调整库存',
  'inventory:transfer': '库存调拨',
  'inventory_check:create': '创建盘点单',
  'inventory_check:list': '查看盘点列表',
  'inventory_check:detail': '查看盘点详情',
  'inventory_check:input': '录入盘点数据',
  'inventory_check:submit': '提交盘点',
  'inventory_check:review': '审核盘点',
  'inventory_check:adjust': '盘点调整',
  'inventory_check:execute': '执行盘点调整',
  'inventory_check:cancel': '作废盘点单',
  'inventory_alert:config:create': '创建预警配置',
  'inventory_alert:config:update': '修改预警配置',
  'inventory_alert:config:delete': '删除预警配置',
  'inventory_alert:config:list': '查看预警配置',
  'inventory_alert:generate': '生成预警',
  'inventory_alert:list': '查看预警列表',
  'inventory_alert:detail': '查看预警详情',
  'inventory_alert:process': '处理预警',
  'inventory_alert:statistics': '预警统计',
  'inventory_ledger:list': '查看流水列表',
  'inventory_ledger:detail': '查看流水详情',
  'inventory_ledger:trace': '物料追溯',
  'inventory_ledger:summary': '库存汇总',
  'inventory_ledger:trend': '库存趋势',
  'inventory_ledger:statistics': '仓库统计',
  'inventory_ledger:export': '导出流水',
  'inventory_ledger:create': '手动补录流水',
  'transfer:create': '创建调拨单',
  'transfer:update': '修改调拨单',
  'transfer:delete': '删除调拨单',
  'transfer:list': '查看调拨列表',
  'transfer:detail': '查看调拨详情',
  'transfer:submit': '提交调拨',
  'transfer:approve': '审批调拨',
  'transfer:execute': '执行调拨',
  'transfer:cancel': '作废调拨单',
  'scrap:create': '创建报废单',
  'scrap:update': '修改报废单',
  'scrap:delete': '删除报废单',
  'scrap:list': '查看报废列表',
  'scrap:detail': '查看报废详情',
  'scrap:submit': '提交报废',
  'scrap:approve': '审批报废',
  'scrap:execute': '执行报废',
  'scrap:cancel': '作废报废单',
  'return:create': '创建退货单',
  'return:update': '修改退货单',
  'return:delete': '删除退货单',
  'return:list': '查看退货列表',
  'return:detail': '查看退货详情',
  'return:submit': '提交退货',
  'return:approve': '审批退货',
  'return:execute': '执行退货',
  'return:cancel': '作废退货单',
  'request:create': '创建领料申请',
  'request:update': '修改领料申请',
  'request:delete': '删除领料申请',
  'request:list': '查看领料申请列表',
  'request:detail': '查看领料申请详情',
  'request:submit': '提交领料申请',
  'request:approve': '审批领料申请',
  'request:cancel': '作废领料申请',
  'approval:view': '查看审批中心',
  'approval:list': '查看审批列表',
  'approval:approve': '执行审批通过',
  'approval:reject': '执行审批驳回',
  'approval:batch': '批量审批',
  'supplier:create': '创建供应商',
  'supplier:update': '修改供应商',
  'supplier:delete': '删除供应商',
  'supplier:list': '查看供应商列表',
  'supplier:detail': '查看供应商详情',
  'supplier:view': '查看供应商',
  'nc:sync': '执行NC同步',
  'nc:config': '配置NC参数',
  'report:view': '查看报表',
  'report:export': '导出报表',
  'report:consumption': '查看消耗报表',
  'report:cost': '查看成本报表',
  'report:inventory-summary': '库存汇总报表',
  'report:inventory-trend': '库存趋势报表',
  'report:inbound-summary': '入库统计报表',
  'report:outbound-summary': '出库统计报表',
  'report:slow-moving': '呆滞物料报表',
  'report:reconciliation': '数据对账报表',
  'report:inventory-age': '库龄分析报表',
  'user:create': '创建用户',
  'user:update': '修改用户',
  'user:delete': '删除用户',
  'user:list': '查看用户列表',
  'user:disable': '禁用用户',
  'user:enable': '启用用户',
  'user:reset_pwd': '重置密码',
  'role:create': '创建角色',
  'role:update': '修改角色',
  'role:delete': '删除角色',
  'role:list': '查看角色列表',
  'purchase:create': '创建采购清单',
  'purchase:list': '查看采购清单',
  'purchase:detail': '查看采购详情',
  'purchase:approve': '审批采购清单',
  'purchase:execute': '执行采购',
  'purchase:cancel': '作废采购清单',
  'notification:list': '查看通知列表',
  'notification:read': '标记已读',
  'notification:delete': '删除通知',
  'log:list': '查看日志列表',
  'log:export': '导出日志',
  'department:create': '创建部门',
  'department:update': '修改部门',
  'department:delete': '删除部门',
  'department:list': '查看部门列表',
  'employee:create': '创建人员',
  'employee:update': '修改人员',
  'employee:delete': '删除人员',
  'employee:list': '查看人员列表',
}

function groupPermissions(permKeys) {
  const groups = {}
  for (const key of permKeys) {
    const cat = key.split(':')[0]
    if (!groups[cat]) groups[cat] = []
    groups[cat].push({ key, label: PERM_LABEL_MAP[key] || key })
  }
  return Object.entries(CATEGORY_LABELS)
    .filter(([cat]) => groups[cat])
    .map(([cat, label]) => ({
      category: cat,
      label,
      permissions: groups[cat],
    }))
}

export default {
  name: 'RoleList',
  setup() {
    const loading = ref(false)
    const tableData = ref([])
    const roleNameMap = ROLE_NAME_MAP
    const allPermissions = ref([])
    const permLoading = ref(false)

    // --- Form dialog state (create + edit) ---
    const formDialogVisible = ref(false)
    const formDialogTitle = ref('')
    const isEditMode = ref(false)
    const form = ref({ role: '', display_name: '', description: '', permissions: [] })
    const originalForm = ref(null)
    const formLoading = ref(false)
    const formSubmitLoading = ref(false)
    const formCheckAll = ref(false)
    const formIsIndeterminate = ref(false)

    const permissionGroups = computed(() =>
      groupPermissions(allPermissions.value)
    )

    // Map category → array of permission keys for group select-all
    const groupPermKeysMap = computed(() => {
      const map = {}
      for (const group of permissionGroups.value) {
        map[group.category] = group.permissions.map(p => p.key)
      }
      return map
    })

    const getGroupChecked = (category) => {
      const keys = groupPermKeysMap.value[category]
      if (!keys || keys.length === 0) return false
      return keys.every(k => form.value.permissions.includes(k))
    }

    const getGroupIndeterminate = (category) => {
      const keys = groupPermKeysMap.value[category]
      if (!keys || keys.length === 0) return false
      const selected = keys.filter(k => form.value.permissions.includes(k))
      return selected.length > 0 && selected.length < keys.length
    }

    const countGroupSelected = (category) => {
      const keys = groupPermKeysMap.value[category] || []
      return keys.filter(k => form.value.permissions.includes(k)).length
    }

    const onGroupCheckAllChange = (category, val) => {
      const keys = groupPermKeysMap.value[category] || []
      const otherKeys = allPermissions.value.filter(k => !keys.includes(k))
      form.value.permissions = val
        ? [...otherKeys, ...keys]
        : otherKeys.filter(k => form.value.permissions.includes(k))
    }

    // Sync checkAll / indeterminate when permissions change
    watch(() => form.value.permissions, (val) => {
      if (allPermissions.value.length > 0) {
        formCheckAll.value = val.length === allPermissions.value.length
        formIsIndeterminate.value = val.length > 0 && val.length < allPermissions.value.length
      }
    }, { deep: true })

    const loadData = async () => {
      loading.value = true
      try {
        const res = await roleAPI.list()
        tableData.value = res.data || []
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }

    const loadAllPermissions = async () => {
      permLoading.value = true
      try {
        const res = await roleAPI.getPermissions()
        allPermissions.value = res.data?.permissions || []
      } catch (error) { console.error('load permissions error:', error) }
      finally { permLoading.value = false }
    }

    const handleCreate = () => {
      isEditMode.value = false
      formDialogTitle.value = '新增角色'
      form.value = { role: '', display_name: '', description: '', permissions: [] }
      originalForm.value = null
      formDialogVisible.value = true
      if (allPermissions.value.length === 0) loadAllPermissions()
    }

    const handleEdit = (row) => {
      isEditMode.value = true
      formDialogTitle.value = `编辑角色 - ${row.display_name || roleNameMap[row.role] || row.role}`
      form.value = {
        role: row.role,
        display_name: row.display_name || '',
        description: row.description || '',
        permissions: [...(row.permissions || [])],
      }
      originalForm.value = {
        role: row.role,
        display_name: form.value.display_name,
        description: form.value.description,
        permissions: [...form.value.permissions],
      }
      formDialogVisible.value = true
      if (allPermissions.value.length === 0) loadAllPermissions()
    }

    const handleDelete = (row) => {
      const displayName = row.display_name || roleNameMap[row.role] || row.role
      ElMessageBox.confirm(
        `确定要删除角色"${displayName}"吗？${row.permissions?.length ? `该角色配置了 ${row.permissions.length} 个权限，删除后不可恢复。` : ''}`,
        '确认删除',
        { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning' }
      ).then(async () => {
        try {
          await roleAPI.delete(row.role)
          ElMessage.success(`角色"${displayName}"已删除`)
          loadData()
        } catch (error) {
          const msg = error.response?.data?.detail || error.message || ''
          // 检查是否因用户占用而删除失败
          if (msg.includes('用户使用此角色')) {
            ElMessageBox.confirm(
              `${msg}\n\n是否同时删除这些用户？删除后用户账户将不可恢复。`,
              '删除角色及关联用户',
              { confirmButtonText: '同时删除用户', cancelButtonText: '取消', type: 'warning' }
            ).then(async () => {
              try {
                await roleAPI.delete(row.role, { force: true })
                ElMessage.success(`角色"${displayName}"及关联用户已删除`)
                loadData()
              } catch (e2) {
                ElMessage.error(e2.response?.data?.detail || e2.message || '删除失败')
              }
            }).catch(() => {})
          } else {
            ElMessage.error(msg || '删除失败')
          }
        }
      }).catch(() => {})
    }

    const onFormCheckAllChange = (val) => {
      form.value.permissions = val ? allPermissions.value.slice() : []
    }

    const onFormSubmit = async () => {
      if (!isEditMode.value && !form.value.role.trim()) {
        ElMessage.warning('请输入角色编码')
        return
      }
      if (!form.value.display_name.trim()) {
        ElMessage.warning('请输入角色名称')
        return
      }

      formSubmitLoading.value = true
      try {
        if (isEditMode.value) {
          const metaChanged =
            form.value.display_name !== originalForm.value?.display_name ||
            form.value.description !== originalForm.value?.description
          if (metaChanged) {
            await roleAPI.update(form.value.role, {
              display_name: form.value.display_name,
              description: form.value.description,
            })
          }
          const sortedNew = [...form.value.permissions].sort()
          const sortedOld = [...(originalForm.value?.permissions || [])].sort()
          const permsChanged = JSON.stringify(sortedNew) !== JSON.stringify(sortedOld)
          if (permsChanged) {
            await roleAPI.updatePermissions(form.value.role, form.value.permissions)
          }
          if (!metaChanged && !permsChanged) {
            ElMessage.info('没有需要保存的更改')
            formSubmitLoading.value = false
            return
          }
          ElMessage.success('角色已更新')
        } else {
          await roleAPI.create({
            name: form.value.role,
            display_name: form.value.display_name,
            description: form.value.description,
            permissions: form.value.permissions,
          })
          ElMessage.success('角色创建成功')
        }
        formDialogVisible.value = false
        loadData()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '操作失败')
      } finally {
        formSubmitLoading.value = false
      }
    }

    onMounted(() => { loadData() })

    return {
      loading, tableData, roleNameMap, allPermissions, permLoading,
      formDialogVisible, formDialogTitle, isEditMode, form,
      formLoading, formSubmitLoading, formCheckAll, formIsIndeterminate,
      permissionGroups,
      getGroupChecked, getGroupIndeterminate, countGroupSelected, onGroupCheckAllChange,
      handleCreate, handleEdit, handleDelete,
      onFormCheckAllChange, onFormSubmit,
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.group-header { margin-bottom: 8px; }
.group-title { font-weight: bold; font-size: 14px; color: #303133; }
.group-count { font-weight: normal; font-size: 12px; color: #909399; margin-left: 4px; }
.perm-grid { display: flex; flex-wrap: wrap; gap: 6px 16px; padding-left: 24px; }
.perm-grid .el-checkbox { margin-right: 0; white-space: nowrap; }
.desc-text { font-size: 13px; color: #606266; }
</style>
