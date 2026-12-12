<template>
  <div class="request-create">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>{{ pageTitle }}<el-tag v-if="isEdit" :type="getStatusType(requestStatus)" size="small" style="margin-left: 10px">{{ getStatusName(requestStatus) }}</el-tag></span>
          <div>
            <el-button @click="handleBack">返回</el-button>
            <el-button v-if="showSave" type="primary" @click="handleSave">保存</el-button>
            <el-button v-if="showSubmit" :type="isEmergency ? 'danger' : 'success'" @click="handleSubmit">
              {{ isEmergency ? '紧急出库' : '提交审批' }}
            </el-button>
          </div>
        </div>
      </template>

      <!-- 领料模式选择（仅新建时） -->
      <el-form-item label="领料模式" v-if="!isEdit" style="margin-bottom: 20px;">
        <el-radio-group v-model="isEmergency" size="large">
          <el-radio-button :value="false">普通领料</el-radio-button>
          <el-radio-button :value="true">
            <span style="color: #e6a23c;">紧急领料</span>
            <el-tooltip content="跳过审批直接出库扣减库存，事后补审批" placement="top">
              <el-icon style="margin-left: 4px; vertical-align: middle;"><QuestionFilled /></el-icon>
            </el-tooltip>
          </el-radio-button>
        </el-radio-group>
      </el-form-item>

      <el-form :model="form" :rules="computedRules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="申请人" prop="applicant_id" v-if="isSuperAdmin">
              <el-select
                v-model="form.applicant_id"
                filterable
                placeholder="请选择申请人"
                style="width: 100%"
                @change="handleApplicantChange"
                :loading="usersLoading"
              >
                <el-option v-for="u in usersList" :key="u.id" :label="(u.real_name || u.username) + ' (' + (u.role || '') + ')'" :value="Number(u.id)" />
              </el-select>
            </el-form-item>
            <el-form-item label="申请人" v-else>
              <el-input :model-value="currentUser.real_name" disabled />
            </el-form-item>
          </el-col>
          <el-col :span="12" v-if="isSuperAdmin">
            <el-form-item label="角色">
              <el-input :model-value="getRoleName(form.applicant_role)" disabled />
            </el-form-item>
          </el-col>
        </el-row>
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
          <el-input v-model="searchKeyword" placeholder="自动识别编码/名称" clearable @keyup.enter="handleSearchMaterial" style="width: 200px" />
        </el-form-item>
        <el-form-item label="规格型号">
          <el-input v-model="specFilter" placeholder="筛选规格" clearable style="width: 140px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearchMaterial" :disabled="aiLoading">
            <el-icon style="vertical-align: middle; margin-right: 4px;"><Search /></el-icon>搜索
          </el-button>
          <el-button type="warning" @click="handleAISearch" :loading="aiLoading">
            AI别名找货
          </el-button>
          <el-button type="warning" @click="openCameraDialog">
            <el-icon style="vertical-align: middle; margin-right: 4px;"><Camera /></el-icon>AI识图找货
          </el-button>
          <input ref="fileInputRef" type="file" accept="image/*" style="display:none" @change="handleFileSelected" />
        </el-form-item>
      </el-form>
      <div v-if="aiExpandedTerms.length > 0" style="margin-bottom: 10px; font-size: 13px; color: #409eff;">
        AI扩展关键词：<el-tag v-for="t in aiExpandedTerms" :key="t" size="small" style="margin-right: 4px;">{{ t }}</el-tag>
      </div>
      <div v-if="identifiedName" style="margin-bottom: 10px; font-size: 13px; color: #67c23a;">
        AI识别结果：<strong>{{ identifiedName }}</strong>
      </div>
      <el-alert v-if="!searchLoading && searched && searchResult.length > 0" :title="`共 ${searchResult.length} 条库存记录`" type="info" show-icon :closable="false" style="margin-bottom: 8px;" />
      <el-table :data="filteredResult" v-loading="searchLoading" border stripe highlight-current-row @row-click="handleSelectMaterial" @row-dblclick="handleSelectMaterial">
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

    <!-- 拍照识别对话框 -->
    <el-dialog v-model="showCameraDialog" title="AI识图找货" width="550px" destroy-on-close @closed="closeCamera">
      <div v-if="!capturedImage" style="text-align: center;">
        <div ref="cameraPreviewRef" class="camera-preview" style="background:#000; border-radius:8px; overflow:hidden; height:350px; display:flex; align-items:center; justify-content:center;">
          <span v-if="cameraStarting" style="color:#fff;">正在启动摄像头...</span>
          <span v-else-if="cameraError" style="color:#f56c6c;">{{ cameraError }}</span>
        </div>
        <div style="margin-top:12px;">
          <el-button type="warning" @click="capturePhoto" :disabled="!cameraReady || cameraStarting" :loading="cameraStarting">
            <el-icon style="margin-right:4px;"><Camera /></el-icon>AI识图找货
          </el-button>
          <el-button @click="handleUploadClick" :loading="aiLoading">
            <el-icon style="margin-right:4px;"><UploadFilled /></el-icon>上传照片
          </el-button>
        </div>
      </div>
      <div v-else style="text-align:center;">
        <img :src="capturedImage" style="max-width:100%; max-height:180px; border-radius:8px; object-fit:contain;" />
        <div v-if="recognizing" style="margin-top:12px;">
          <el-icon class="is-loading" style="font-size:20px; color:#4f7eff;"><Loading /></el-icon>
          <span style="font-size:13px; color:#909399; margin-left:6px;">AI找货中...</span>
        </div>
        <div v-if="suggestKeywords.length > 0" style="margin-top:12px;">
          <div style="font-size:13px; color:#909399; margin-bottom:6px;">识别关键词：</div>
          <el-tag
            v-for="kw in suggestKeywords" :key="kw"
            type="warning"
            size="large"
            effect="plain"
            style="margin:4px; cursor:pointer;"
            @click="pickKeyword(kw)"
          >{{ kw }}</el-tag>
        </div>
        <div style="margin-top:12px;">
          <el-button @click="retakePhoto">重新拍摄</el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Search, Camera, QuestionFilled, Loading } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox, ElNotification } from 'element-plus'
import { requestAPI, materialAPI, inventoryAPI, userAPI } from '@/api/services'
import safeStorage from '@/utils/safeStorage'
import { useStore } from '@/stores'
import { ROLES } from '@/config/permissions'

export default {
  name: 'RequestCreate',
  components: { Search, Camera, QuestionFilled, Loading },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const store = useStore()
    const formRef = ref()
    const isSuperAdmin = computed(() => store.userRole === 'super_admin' || store.user?.role === 'super_admin' || store.user?.is_admin)
    const currentUser = computed(() => store.user || {})
    const materialInputRef = ref()
    const fileInputRef = ref()
    const isEdit = ref(false)
    const requestStatus = ref('')
    const stockList = ref([])
    const selectedMaterial = ref(null)

    // 紧急领料
    const isEmergency = ref(false)

    // 物料搜索对话框
    const showMaterialDialog = ref(false)
    const searchKeyword = ref('')
    const specFilter = ref('')
    const searchResult = ref([])
    const searchLoading = ref(false)
    const searched = ref(false)

    // 规格型号筛选
    const filteredResult = computed(() => {
      if (!specFilter.value.trim()) return searchResult.value
      const kw = specFilter.value.trim()
      return searchResult.value.filter(m => (m.specification || '').includes(kw))
    })
    const aiLoading = ref(false)
    const aiExpandedTerms = ref([])
    const identifiedName = ref('')
    const usersList = ref([])

    // 拍照识别
    const showCameraDialog = ref(false)
    const cameraPreviewRef = ref(null)
    const cameraReady = ref(false)
    const cameraStarting = ref(false)
    const cameraError = ref('')
    const capturedImage = ref('')
    let cameraStream = null
    const cameraKeyword = ref('')
    const suggestKeywords = ref([])

    const form = reactive({
      applicant_id: '',
      applicant_role: '',
      material_id: '',
      quantity: 1,
      specification: '',
      unit: '',
      reason: '',
      remark: '',
      expected_date: new Date().toISOString().slice(0, 10),
      urgency_level: 'normal',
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
      if (!isEdit.value) {
        return isEmergency.value ? '紧急领料出库' : '新增领料申请'
      }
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

    const getRoleName = (role) => {
      const map = {
        super_admin: '超级管理员', warehouse_manager: '仓库管理员', warehouse_operator: '仓库操作员',
        procurement_officer: '采购员', technical_officer: '技术员', finance: '财务',
        receiving_inspector: '验收员', team_leader: '班长', employee: '员工',
        department_leader: '部门领导', viewer: '观察员'
      }
      return map[role] || role || '-'
    }

    const baseRules = {
      applicant_id: [{ required: true, message: '申请人不存在，请联系管理员分配账号进行领料', trigger: 'blur' }],
      material_id: [{ required: true, message: '请选择物料', trigger: 'change' }],
      quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }],
      reason: [{ required: true, message: '请输入用途', trigger: 'blur' }]
    }

    const computedRules = computed(() => baseRules)

    const handleSearchMaterial = async () => {
      searchLoading.value = true
      searched.value = true
      aiExpandedTerms.value = []
      identifiedName.value = ''
      try {
        const params = { page: 1, page_size: 500 }
        const keyword = searchKeyword.value.trim()
        if (keyword) {
          params.search = keyword
        }
        const res = await inventoryAPI.query(params)
        let list = res.data?.list || []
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
      if (!keyword) {
        ElMessage.warning('请先输入物料名称关键词')
        return
      }
      aiLoading.value = true
      searched.value = true
      aiExpandedTerms.value = []
      identifiedName.value = ''
      try {
        const res = await materialAPI.aiSearch(keyword)
        const data = res.data || {}
        searchResult.value = (data.list || []).map(m => ({ ...m, _aiMatched: true }))
        aiExpandedTerms.value = data.ai_expanded || []
        if (data.ai_warning) {
          showAIError('AI语义拓展失败', data.ai_warning)
        }
      } catch (error) {
        console.error(error)
        const msg = error.response?.data?.detail || error.response?.data?.message || 'AI搜索失败'
        showAIError('AI搜索失败', msg)
        searchResult.value = []
      } finally {
        aiLoading.value = false
      }
    }

    // ========== 拍照识别 ==========

    const handleUploadClick = () => {
      // 保持对话框打开，直接触发文件选择
      showCameraDialog.value = true
      if (cameraStream) {
        closeCamera()
      }
      setTimeout(() => fileInputRef.value?.click(), 150)
    }

    const openCameraDialog = async () => {
      // 关闭物料搜索对话框避免overlay遮挡
      showMaterialDialog.value = false
      showCameraDialog.value = true
      capturedImage.value = ''
      cameraKeyword.value = ''
      cameraError.value = ''
      cameraReady.value = false
      cameraStarting.value = true

      try {
        await nextTick()
        cameraStream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 720 } }
        })

        if (!cameraPreviewRef.value) { cameraStarting.value = false; return }

        const existing = cameraPreviewRef.value.querySelector('video')
        if (existing) existing.remove()

        const video = document.createElement('video')
        video.setAttribute('playsinline', 'true')
        video.setAttribute('autoplay', 'true')
        video.style.width = '100%'
        video.style.height = '100%'
        video.style.objectFit = 'cover'
        video.style.borderRadius = '8px'
        video.srcObject = cameraStream
        cameraPreviewRef.value.appendChild(video)

        await video.play()
        cameraReady.value = true
      } catch (e) {
        cameraError.value = '摄像头启动失败: ' + (e.message || '请检查权限和连接')
      } finally {
        cameraStarting.value = false
      }
    }

    const recognizing = ref(false)

    // AI 错误提示：URL 转可点击链接，长时长不闪退
    const showAIError = (title, rawMsg) => {
      const linkify = (text) => {
        return (text || '').replace(/(https?:\/\/[^\s一-鿿]+)/g, '<a href="$1" target="_blank" style="color:#409eff;text-decoration:underline;">$1</a>')
      }
      ElNotification({
        title,
        message: linkify(rawMsg),
        type: 'error',
        duration: 20000,
        dangerouslyUseHTMLString: true,
      })
    }

    const fetchSuggestKeywords = async () => {
      suggestKeywords.value = []
      recognizing.value = true
      try {
        const res = await materialAPI.imageFeatures(capturedImage.value)
        const data = res.data || {}
        const list = data.list || []
        const kws = data.keywords || []

        if (list.length > 0) {
          // 有匹配物料：直接填充第一个
          const m = list[0]
          form.material_id = m.id || m.material_id
          selectedMaterial.value = { id: m.id || m.material_id, code: m.code || m.material_code, name: m.name || m.material_name, specification: m.specification, unit: m.unit || m.material_unit }
          form.specification = m.specification || ''
          form.unit = m.unit || m.material_unit || ''
          loadStock(form.material_id)
          showCameraDialog.value = false
          closeCamera()
          ElMessage.success(`已识别并填入：${m.name || m.material_name}`)
        } else {
          // 没有匹配：清空，提示
          ElMessage.info('AI未找到匹配物料，请手动搜索')
        }
        suggestKeywords.value = kws
      } catch (e) {
        console.error('图片识别失败', e)
        const msg = e.response?.data?.message || e.response?.data?.detail || e.message || '图片识别失败'
        showAIError('AI找货失败', msg)
        suggestKeywords.value = []
      } finally {
        recognizing.value = false
      }
    }

    const capturePhoto = () => {
      if (!cameraPreviewRef.value || !cameraReady.value) return
      const video = cameraPreviewRef.value.querySelector('video')
      if (!video) return

      const canvas = document.createElement('canvas')
      canvas.width = video.videoWidth || 640
      canvas.height = video.videoHeight || 480
      const ctx = canvas.getContext('2d')
      ctx.drawImage(video, 0, 0)
      capturedImage.value = canvas.toDataURL('image/jpeg', 0.9)
      cameraReady.value = false
      cameraKeyword.value = ''
      fetchSuggestKeywords()
    }

    const retakePhoto = () => {
      capturedImage.value = ''
      cameraKeyword.value = ''
      suggestKeywords.value = []
      cameraError.value = ''
      // Stop old stream and restart
      if (cameraStream) {
        cameraStream.getTracks().forEach(t => t.stop())
        cameraStream = null
      }
      navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment', width: { ideal: 640 }, height: { ideal: 480 } },
      }).then(stream => {
        cameraStream = stream
        cameraReady.value = true
        const video = document.createElement('video')
        video.setAttribute('playsinline', 'true')
        video.setAttribute('autoplay', 'true')
        video.style.width = '100%'
        video.style.height = '100%'
        video.style.objectFit = 'cover'
        video.srcObject = stream
        if (cameraPreviewRef.value) {
          cameraPreviewRef.value.innerHTML = ''
          cameraPreviewRef.value.appendChild(video)
        }
      }).catch(e => {
        cameraError.value = '无法重新启动摄像头: ' + (e.message || '')
      })
    }

    const pickKeyword = async (kw) => {
      if (!kw) return
      showCameraDialog.value = false
      searchKeyword.value = kw
      showMaterialDialog.value = true
      await handleAISearch()
      await handleAISearch()
      showMaterialDialog.value = true
    }

    const closeCamera = () => {
      cameraReady.value = false
      capturedImage.value = ''
      cameraKeyword.value = ''
      suggestKeywords.value = []
      cameraError.value = ''
      if (cameraStream) {
        cameraStream.getTracks().forEach(t => t.stop())
        cameraStream = null
      }
    }

    const handleFileSelected = async (e) => {
      const file = e.target.files?.[0]
      if (!file) return
      const reader = new FileReader()
      reader.onload = async () => {
        capturedImage.value = reader.result
        cameraKeyword.value = ''
        showCameraDialog.value = true
        fetchSuggestKeywords()
      }
      reader.readAsDataURL(file)
      e.target.value = ''
    }

    const handleSelectMaterial = (row) => {
      form.material_id = row.material_id || row.id
      selectedMaterial.value = { id: row.material_id || row.id, code: row.material_code, name: row.material_name, specification: row.specification, unit: row.material_unit || row.unit }
      form.specification = row.specification || ''
      form.unit = row.material_unit || row.unit || ''
      showMaterialDialog.value = false
      loadStock(form.material_id)
    }

    const handleClearMaterial = () => {
      form.material_id = ''
      selectedMaterial.value = null
      form.specification = ''
      form.unit = ''
      stockList.value = []
    }

    const usersLoading = ref(false)
    const loadUsers = async () => {
      usersLoading.value = true
      try {
        if (isSuperAdmin.value) {
          const res = await userAPI.list({ page: 1, page_size: 100 })
          const list = res?.data?.list || res?.data || []
          usersList.value = Array.isArray(list) ? list : (list ? [list] : [])
        } else {
          const res = await userAPI.lookup()
          const user = res.data
          usersList.value = user ? [user] : []
        }
      } catch (error) {
        console.error('加载用户列表失败', error)
      } finally {
        usersLoading.value = false
      }
    }

    const handleApplicantChange = (userId) => {
      const user = usersList.value.find(u => Number(u.id) === Number(userId))
      if (user) {
        form.applicant_role = user.role
        formRef.value?.validateField('applicant_id')
      } else {
        form.applicant_role = ''
      }
    }

    const handleApplicantBlur = () => {
      if (!form.applicant_id) {
        formRef.value?.validateField('applicant_id')
      }
    }

    const handleOpenMaterialDialog = () => {
      searchKeyword.value = ''
      searched.value = false
      searchResult.value = []
      aiExpandedTerms.value = []
      identifiedName.value = ''
      showMaterialDialog.value = true
      handleSearchMaterial()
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
        if (!isEdit.value) {
          payload.requester_id = form.applicant_id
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
          const msg = error?.response?.data?.detail || error?.message || '保存失败'
          ElMessage.error(msg)
        }
      }
    }

    const handleSubmit = async () => {
      try {
        await formRef.value.validate()

        // 紧急领料：调用紧急出库接口
        if (isEmergency.value) {
          try {
            await ElMessageBox.confirm(
              `确认紧急出库？将立即扣减库存，事后需要补审批。`,
              '紧急领料确认',
              { type: 'warning', confirmButtonText: '确认出库', cancelButtonText: '取消' }
            )
          } catch { return }

          const payload = {
            material_id: form.material_id,
            quantity: form.quantity,
            reason: form.reason,
          }
          await requestAPI.emergencyOutbound(payload)
          ElMessage.success('紧急领料出库成功，等待事后审批')
          router.push('/request/list')
          return
        }

        // 普通领料
        if (isEdit.value && requestStatus.value === 'draft') {
          await requestAPI.submit(route.query.id)
          ElMessage.success('提交审批成功')
        } else {
          const payload = {
            material_id: form.material_id,
            quantity: form.quantity,
            reason: form.reason,
            expected_date: form.expected_date || undefined,
            urgency_level: form.urgency_level,
            requester_id: form.applicant_id
          }
          await requestAPI.createAndSubmit(payload)
          ElMessage.success('提交成功')
        }
        router.push('/request')
      } catch (error) {
        if (error !== 'cancel') {
          console.error(error)
          const msg = error?.response?.data?.detail || error?.message || '提交失败'
          ElMessage.error(msg)
        }
      }
    }

    onBeforeUnmount(() => {
      closeCamera()
    })

    onMounted(async () => {
      await loadUsers()
      if (route.query.id) {
        isEdit.value = true
        try {
          const res = await requestAPI.getDetail(route.query.id)
          const data = res.data
          form.applicant_id = data.requester_id || ''
          form.applicant_role = data.requester_role || ''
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
          loadStock(data.material_id)
        } catch (error) {
          console.error('加载申请详情失败', error)
        }
      } else if (route.query.copy_from) {
        try {
          const res = await requestAPI.getDetail(route.query.copy_from)
          const data = res.data
          form.applicant_id = data.requester_id || ''
          form.material_id = data.material_id
          form.quantity = data.quantity
          form.specification = data.specification || ''
          form.unit = data.unit || ''
          form.reason = data.reason || ''
          form.urgency_level = data.urgency_level || 'normal'
          selectedMaterial.value = { id: data.material_id, code: data.material_code, name: data.material_name, specification: data.specification, unit: data.unit }
          loadStock(data.material_id)
        } catch (error) {
          console.error('加载申领模板失败', error)
        }
      } else {
        try {
          const info = store.user || safeStorage.getJSON('wms_user') || {}
          if (info.id && usersList.value.some(u => Number(u.id) === Number(info.id))) {
            form.applicant_id = info.id
            form.applicant_role = info.role || ''
            handleApplicantChange(info.id)
          } else if (usersList.value.length > 0) {
            form.applicant_id = usersList.value[0].id
            handleApplicantChange(form.applicant_id)
          }
        } catch (e) { /* ignore */ }
      }
    })

    return {
      formRef, materialInputRef, fileInputRef, isEdit, form, stockList, materialDisplay,
      isSuperAdmin, currentUser,
      pageTitle, showSave, showSubmit, isReadonly, getStatusType, getStatusName, getRoleName,
      showMaterialDialog, searchKeyword, specFilter, searchResult, filteredResult, searchLoading, searched,
      aiLoading, aiExpandedTerms, identifiedName, usersList, usersLoading,
      handleSearchMaterial, handleAISearch, handleFileSelected,
      handleSelectMaterial, handleClearMaterial, handleOpenMaterialDialog,
      // 拍照识别
      showCameraDialog, cameraPreviewRef, cameraReady, cameraStarting, cameraError,
      capturedImage, cameraKeyword, suggestKeywords, recognizing,
      openCameraDialog, capturePhoto, retakePhoto, pickKeyword, closeCamera, handleUploadClick,
      handleApplicantChange, handleApplicantBlur,
      handleBack, handleSave, handleSubmit,
      // 紧急领料
      isEmergency, computedRules,
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.camera-preview { min-height: 200px; }
</style>
