<template>
  <div class="request-create">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>{{ pageTitle }}<el-tag v-if="isEdit" :type="getStatusType(requestStatus)" size="small" style="margin-left: 10px">{{ getStatusName(requestStatus) }}</el-tag></span>
          <div>
            <el-button @click="handleBack">返回</el-button>
            <el-button v-if="showSave" type="primary" @click="handleSave">保存</el-button>
            <el-button v-if="showSubmit" type="success" @click="handleSubmit">提交审批</el-button>
          </div>
        </div>
      </template>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="物料" prop="material_id">
              <el-input
                ref="materialInputRef"
                v-model="materialDisplay"
                placeholder="点击搜索物料"
                readonly
                :disabled="isReadonly"
                clearable
                @clear="handleClearMaterial"
                @click="handleOpenMaterialDialog"
              >
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
              </el-input>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="申请数量" prop="quantity">
              <el-input-number v-model="form.quantity" :min="1" :step="1" :disabled="isReadonly" controls-position="right" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="规格型号">
              <el-input v-model="form.specification" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="单位">
              <el-input v-model="form.unit" disabled />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- 库存信息 -->
        <el-form-item label="库存信息" v-if="stockList.length > 0">
          <el-table :data="stockList" size="small" border stripe max-height="200">
            <el-table-column prop="warehouse_name" label="仓库" width="120" />
            <el-table-column prop="location_code" label="库位" width="120" />
            <el-table-column prop="quantity" label="库存数量" width="100" />
            <el-table-column prop="available_quantity" label="可用数量" width="100" />
          </el-table>
        </el-form-item>
        <div v-else-if="form.material_id" style="margin-bottom: 20px; color: #909399; font-size: 13px;">
          暂无库存信息
        </div>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="期望领料日期" prop="expected_date">
              <el-date-picker v-model="form.expected_date" type="date" placeholder="请选择日期" :disabled="isReadonly" style="width: 100%" value-format="YYYY-MM-DD" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="紧急程度" prop="urgency_level">
              <el-select v-model="form.urgency_level" placeholder="请选择" :disabled="isReadonly" style="width: 100%">
                <el-option label="普通" value="normal" />
                <el-option label="紧急" value="urgent" />
                <el-option label="非常紧急" value="very_urgent" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="用途" prop="reason">
          <el-input v-model="form.reason" type="textarea" :rows="2" :disabled="isReadonly" placeholder="请输入用途" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" :disabled="isReadonly" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 物料搜索对话框 -->
    <el-dialog v-model="showMaterialDialog" title="搜索物料" width="750px" destroy-on-close>
      <el-form :inline="true">
        <el-form-item label="关键词">
          <el-input v-model="searchKeyword" placeholder="物料编码 / 名称" clearable @keyup.enter="handleSearchMaterial" style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearchMaterial" :disabled="aiLoading">
            <el-icon style="vertical-align: middle; margin-right: 4px;"><Search /></el-icon>搜索
          </el-button>
          <el-button type="success" @click="handleAISearch" :loading="aiLoading" :disabled="!searchKeyword.trim()">
            AI搜索
          </el-button>
          <el-button @click="handleImageUpload" :loading="aiLoading">
            <el-icon style="vertical-align: middle; margin-right: 4px;"><Camera /></el-icon>拍照识别
          </el-button>
          <input ref="fileInputRef" type="file" accept="image/*" capture="environment" style="display:none" @change="handleFileSelected" />
        </el-form-item>
      </el-form>
      <div v-if="aiExpandedTerms.length > 0" style="margin-bottom: 10px; font-size: 13px; color: #409eff;">
        AI扩展关键词：<el-tag v-for="t in aiExpandedTerms" :key="t" size="small" style="margin-right: 4px;">{{ t }}</el-tag>
      </div>
      <div v-if="identifiedName" style="margin-bottom: 10px; font-size: 13px; color: #67c23a;">
        AI识别结果：<strong>{{ identifiedName }}</strong>
      </div>
      <el-alert v-if="!searchLoading && searched && searchResult.length > 0" :title="`共 ${searchResult.length} 条库存记录`" type="info" show-icon :closable="false" style="margin-bottom: 8px;" />
      <el-table :data="searchResult" v-loading="searchLoading" border stripe highlight-current-row @row-click="handleSelectMaterial" @row-dblclick="handleSelectMaterial">
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" />
        <el-table-column prop="specification" label="规格型号" width="120" />
        <el-table-column prop="unit" label="单位" width="60" />
        <el-table-column prop="warehouse_name" label="仓库" width="100" />
        <el-table-column prop="quantity" label="库存数量" width="90" align="right" />
        <el-table-column label="匹配方式" width="80">
          <template #default="{ row }">
            <el-tag v-if="row._aiMatched" size="small" type="success">AI匹配</el-tag>
            <el-tag v-else size="small" type="info">关键词</el-tag>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 10px; text-align: center; color: #909399; font-size: 13px;" v-if="!searchLoading && searchResult.length === 0 && searched">
        未找到匹配的物料
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Search, Camera } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { requestAPI, materialAPI, inventoryAPI } from '@/api/services'

export default {
  name: 'RequestCreate',
  components: { Search, Camera },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const formRef = ref()
    const materialInputRef = ref()
    const fileInputRef = ref()
    const isEdit = ref(false)
    const requestStatus = ref('')
    const stockList = ref([])
    const selectedMaterial = ref(null)

    // 物料搜索对话框
    const showMaterialDialog = ref(false)
    const searchKeyword = ref('')
    const searchResult = ref([])
    const searchLoading = ref(false)
    const searched = ref(false)
    const aiLoading = ref(false)
    const aiExpandedTerms = ref([])
    const identifiedName = ref('')

    const form = reactive({
      material_id: '',
      quantity: 1,
      specification: '',
      unit: '',
      reason: '',
      remark: '',
      expected_date: new Date().toISOString().slice(0, 10),
      urgency_level: 'normal'
    })

    const materialDisplay = computed({
      get: () => {
        if (!form.material_id) return ''
        const m = selectedMaterial.value
        return m ? `${m.code} - ${m.name}` : ''
      },
      set: () => {}
    })

    const pageTitle = computed(() => {
      if (!isEdit.value) return '新增领料申请'
      const statusMap = { draft: '编辑草稿', pending_leader_review: '申请详情', pending_warehouse_outbound: '申请详情', leader_rejected: '申请详情', completed: '申请详情' }
      return statusMap[requestStatus.value] || '申请详情'
    })

    const showSave = computed(() => !isEdit.value || requestStatus.value === 'draft')
    const showSubmit = computed(() => !isEdit.value || requestStatus.value === 'draft')

    const isReadonly = computed(() => isEdit.value && requestStatus.value !== 'draft')

    const getStatusType = (status) => {
      const map = { draft: 'info', pending_team_leader: 'warning', pending_dept_leader: 'warning', pending_warehouse_outbound: 'success', leader_rejected: 'danger', completed: 'primary' }
      return map[status] || 'info'
    }
    const getStatusName = (status) => {
      const map = { draft: '待提交', pending_team_leader: '待班长审批', pending_dept_leader: '待部门审批', pending_warehouse_outbound: '已审批', leader_rejected: '已驳回', completed: '已领料' }
      return map[status] || status
    }

    const rules = {
      material_id: [{ required: true, message: '请选择物料', trigger: 'change' }],
      quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }],
      reason: [{ required: true, message: '请输入用途', trigger: 'blur' }]
    }

    const handleSearchMaterial = async () => {
      searchLoading.value = true
      searched.value = true
      aiExpandedTerms.value = []
      identifiedName.value = ''
      try {
        const params = { page: 1, page_size: 9999 }
        const keyword = searchKeyword.value.trim()
        if (keyword) {
          params.material_code = keyword
          params.material_name = keyword
        }
        const res = await inventoryAPI.query(params)
        let list = res.data?.list || []
        // 按物料去重，同物料显示一条
        const seen = new Set()
        list = list.filter(item => {
          const key = item.material_id || item.material_code
          if (!key || seen.has(key)) return false
          seen.add(key)
          return true
        })
        searchResult.value = list.map(m => ({ ...m, _aiMatched: false }))
      } catch (error) {
        console.error(error)
        searchResult.value = []
      } finally {
        searchLoading.value = false
      }
    }

    const handleAISearch = async () => {
      const keyword = searchKeyword.value.trim()
      if (!keyword) return
      aiLoading.value = true
      searched.value = true
      aiExpandedTerms.value = []
      identifiedName.value = ''
      try {
        const res = await materialAPI.aiSearch(keyword)
        const data = res.data || {}
        searchResult.value = (data.list || []).map(m => ({ ...m, _aiMatched: true }))
        aiExpandedTerms.value = data.ai_expanded || []
      } catch (error) {
        console.error(error)
        const msg = error.response?.data?.detail || error.response?.data?.message || 'AI搜索失败'
        ElMessage.error(msg)
        searchResult.value = []
      } finally {
        aiLoading.value = false
      }
    }

    const handleImageUpload = () => {
      fileInputRef.value?.click()
    }

    const handleFileSelected = async (e) => {
      const file = e.target.files?.[0]
      if (!file) return
      aiLoading.value = true
      searched.value = true
      aiExpandedTerms.value = []
      identifiedName.value = ''
      try {
        const res = await materialAPI.imageSearch(file)
        const data = res.data || {}
        searchResult.value = (data.list || []).map(m => ({ ...m, _aiMatched: true }))
        identifiedName.value = data.identified_name || ''
      } catch (error) {
        console.error(error)
        const msg = error.response?.data?.detail || error.response?.data?.message || '图片识别失败'
        ElMessage.error(msg)
        searchResult.value = []
      } finally {
        aiLoading.value = false
        e.target.value = ''
      }
    }

    const handleSelectMaterial = (row) => {
      form.material_id = row.material_id || row.id
      selectedMaterial.value = { id: row.material_id || row.id, code: row.material_code, name: row.material_name, specification: row.specification, unit: row.material_unit || row.unit }
      form.specification = row.specification || ''
      form.unit = row.material_unit || row.unit || ''
      showMaterialDialog.value = false

      // 查询库存
      loadStock(form.material_id)
    }

    const handleClearMaterial = () => {
      form.material_id = ''
      selectedMaterial.value = null
      form.specification = ''
      form.unit = ''
      stockList.value = []
    }

    const handleOpenMaterialDialog = () => {
      searchKeyword.value = ''
      searched.value = false
      searchResult.value = []
      aiExpandedTerms.value = []
      identifiedName.value = ''
      showMaterialDialog.value = true
    }

    const loadStock = async (materialId) => {
      try {
        const res = await inventoryAPI.query({ material_id: materialId })
        stockList.value = res.data?.list || []
      } catch (error) {
        console.error(error)
        stockList.value = []
      }
    }

    const handleBack = () => { router.back() }

    const handleSave = async () => {
      try {
        await formRef.value.validate()
        const payload = {
          material_id: form.material_id,
          quantity: form.quantity,
          reason: form.reason,
          expected_date: form.expected_date || undefined,
          urgency_level: form.urgency_level
        }
        if (isEdit.value) {
          await requestAPI.update(route.query.id, payload)
          ElMessage.success('保存成功')
        } else {
          await requestAPI.create(payload)
          ElMessage.success('保存成功')
        }
        router.push('/request')
      } catch (error) {
        if (error !== 'cancel') {
          console.error(error)
          ElMessage.error('保存失败')
        }
      }
    }

    const handleSubmit = async () => {
      try {
        await formRef.value.validate()
        if (isEdit.value && requestStatus.value === 'draft') {
          // 草稿提交审批
          await requestAPI.submit(route.query.id)
          ElMessage.success('提交审批成功')
        } else {
          // 新建并提交
          const payload = {
            material_id: form.material_id,
            quantity: form.quantity,
            reason: form.reason,
            expected_date: form.expected_date || undefined,
            urgency_level: form.urgency_level
          }
          await requestAPI.createAndSubmit(payload)
          ElMessage.success('提交成功')
        }
        router.push('/request')
      } catch (error) {
        if (error !== 'cancel') {
          console.error(error)
          ElMessage.error('提交失败')
        }
      }
    }

    onMounted(async () => {
      if (route.query.id) {
        isEdit.value = true
        try {
          const res = await requestAPI.getDetail(route.query.id)
          const data = res.data
          form.material_id = data.material_id
          form.quantity = data.quantity
          form.specification = data.specification || ''
          form.unit = data.unit || ''
          form.reason = data.reason || ''
          form.remark = ''
          form.expected_date = data.expected_date || new Date().toISOString().slice(0, 10)
          form.urgency_level = data.urgency_level || 'normal'
          requestStatus.value = data.status || ''
          selectedMaterial.value = { id: data.material_id, code: data.material_code, name: data.material_name, specification: data.specification, unit: data.unit }
          // 加载库存信息
          loadStock(data.material_id)
        } catch (error) {
          console.error('加载申请详情失败', error)
        }
      }
    })

    return {
      formRef, materialInputRef, fileInputRef, isEdit, form, rules, stockList, materialDisplay,
      pageTitle, showSave, showSubmit, isReadonly, getStatusType, getStatusName,
      showMaterialDialog, searchKeyword, searchResult, searchLoading, searched,
      aiLoading, aiExpandedTerms, identifiedName,
      handleSearchMaterial, handleAISearch, handleImageUpload, handleFileSelected,
      handleSelectMaterial, handleClearMaterial, handleOpenMaterialDialog,
      handleBack, handleSave, handleSubmit
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
</style>
