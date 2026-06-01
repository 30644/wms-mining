<template>
  <div class="inventory-check">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>库存盘点</span>
          <el-button type="primary" @click="handleCreate">新建盘点单</el-button>
        </div>
      </template>
      
      <!-- 搜索区域 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="盘点单号">
          <el-input v-model="searchForm.order_no" placeholder="请输入单号" clearable style="width: 180px" @keyup.enter="loadData" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="searchForm.status" @change="loadData">
            <el-radio-button label="">全部</el-radio-button>
            <el-radio-button label="draft">草稿</el-radio-button>
            <el-radio-button label="pending_review">待审核</el-radio-button>
            <el-radio-button label="approved">已审核</el-radio-button>
            <el-radio-button label="completed">已完成</el-radio-button>
            <el-radio-button label="cancelled">已取消</el-radio-button>
          </el-radio-group>
        </el-form-item>
      </el-form>
      
      <!-- 表格 -->
      <el-table :data="tableData" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="order_no" label="盘点单号" width="150" sortable />
        <el-table-column prop="warehouse_name" label="仓库" width="120" sortable />
        <el-table-column prop="check_type" label="盘点类型" width="100" sortable :filters="[{text:'全盘',value:'full'},{text:'抽盘',value:'partial'}]" filter-placement="bottom">
          <template #default="{ row }">
            {{ row.check_type === 'full' ? '全盘' : '抽盘' }}
          </template>
        </el-table-column>
        <el-table-column prop="total_items" label="物料项数" width="80" sortable />
        <el-table-column prop="checked_items" label="已盘项数" width="80" sortable />
        <el-table-column prop="discrepancy_count" label="差异项数" width="80" sortable />
        <el-table-column prop="status" label="状态" width="80" sortable :filters="[{text:'草稿',value:'draft'},{text:'待审核',value:'pending_review'},{text:'已审核',value:'approved'},{text:'已完成',value:'completed'}]" filter-placement="bottom">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusName(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="creator_name" label="创建人" width="80" sortable />
        <el-table-column prop="create_time" label="创建时间" width="160" sortable />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button v-if="row.status === 'draft'" type="primary" link @click="handleInput(row)">录入</el-button>
            <el-button v-if="row.status === 'draft'" type="warning" link @click="handleSubmit(row)">提交</el-button>
            <el-button v-if="row.status === 'pending_review'" type="success" link @click="handleReview(row)">审核</el-button>
            <el-button v-if="row.status === 'approved'" type="danger" link @click="handleExecute(row)">执行调整</el-button>
            <el-popconfirm v-if="row.status === 'draft' || row.status === 'pending_review'" title="确定作废该盘点单？" @confirm="handleCancel(row)">
              <template #reference>
                <el-button type="danger" link>作废</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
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
    
    <!-- 新建盘点单对话框 -->
    <el-dialog v-model="createVisible" title="新建盘点单" width="500px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="仓库" prop="warehouse_id">
          <el-select v-model="form.warehouse_id" placeholder="请选择仓库">
            <el-option v-for="w in warehouses" :key="w.id" :label="w.warehouse_name" :value="w.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="盘点类型" prop="check_type">
          <el-radio-group v-model="form.check_type">
            <el-radio label="full">全盘</el-radio>
            <el-radio label="partial">抽盘</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="盘点日期" prop="check_date">
          <el-date-picker v-model="form.check_date" type="date" placeholder="请选择日期" style="width: 100%" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateSubmit">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 盘点数据录入对话框 -->
    <el-dialog v-model="inputVisible" title="盘点数据录入" width="900px">
      <el-table :data="checkItems" border max-height="400">
        <el-table-column prop="material_code" label="物料编码" width="120" />
        <el-table-column prop="material_name" label="物料名称" min-width="150" />
        <el-table-column prop="system_quantity" label="系统库存" width="100" />
        <el-table-column label="盘点数量" width="120">
          <template #default="{ row }">
            <el-input-number v-model="row.actual_quantity" :min="0" size="small" />
          </template>
        </el-table-column>
        <el-table-column label="差异" width="100">
          <template #default="{ row }">
            <span :class="{ 'text-danger': row.actual_quantity !== row.system_quantity }">
              {{ row.actual_quantity - row.system_quantity }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="备注">
          <template #default="{ row }">
            <el-input v-model="row.remark" size="small" placeholder="请输入备注" />
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="inputVisible = false">取消</el-button>
        <el-button type="primary" @click="handleInputSubmit">保存</el-button>
      </template>
    </el-dialog>
    
    <!-- 审核对话框 -->
    <el-dialog v-model="reviewVisible" title="审核盘点单" width="500px">
      <div v-if="currentOrder.id" style="margin-bottom: 16px; padding: 12px; background: #f5f7fa; border-radius: 4px; line-height: 2; font-size: 14px;">
        <span style="margin-right: 20px;"><b>单号：</b>{{ currentOrder.check_no }}</span>
        <span style="margin-right: 20px;"><b>仓库：</b>{{ currentOrder.warehouse_name }}</span>
        <span><b>物料项数：</b>{{ currentOrder.total_items }}</span>
      </div>
      <el-form label-width="100px">
        <el-form-item label="审核结果">
          <el-radio-group v-model="reviewForm.approved">
            <el-radio :label="true">通过</el-radio>
            <el-radio :label="false">驳回</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="审核意见">
          <el-input v-model="reviewForm.review_comment" type="textarea" :rows="3" placeholder="请输入审核意见（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewVisible = false">取消</el-button>
        <el-button type="primary" @click="handleReviewSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { inventoryCheckAPI, warehouseAPI } from '@/api/services'

export default {
  name: 'InventoryCheck',
  setup() {
    const loading = ref(false)
    const createVisible = ref(false)
    const inputVisible = ref(false)
    const reviewVisible = ref(false)
    const formRef = ref(null)
    const tableData = ref([])
    const warehouses = ref([])
    const checkItems = ref([])
    const currentOrder = ref({})
    
    const searchForm = reactive({ order_no: '', status: '' })
    const pagination = reactive({ page: 1, pageSize: 20, total: 0 })
    
    const form = reactive({ warehouse_id: '', check_type: 'full', check_date: new Date().toISOString().slice(0, 10), remark: '' })
    const rules = { warehouse_id: [{ required: true, message: '请选择仓库', trigger: 'change' }] }
    
    const reviewForm = reactive({ approved: true, review_comment: '' })
    
    const getStatusType = (status) => {
      const map = { draft: 'info', pending_review: 'warning', approved: 'success', completed: '', cancelled: 'danger' }
      return map[status] || 'info'
    }

    const getStatusName = (status) => {
      const map = { draft: '草稿', pending_review: '待审核', approved: '已审核', completed: '已完成', cancelled: '已取消' }
      return map[status] || status
    }
    
    const loadData = async () => {
      loading.value = true
      try {
        const res = await inventoryCheckAPI.getOrderList({ ...searchForm, page: pagination.page, page_size: pagination.pageSize })
        tableData.value = res.data.list || []
        pagination.total = res.data.total || 0
      } catch (error) { console.error(error) }
      finally { loading.value = false }
    }
    
    const loadWarehouses = async () => {
      try {
        const res = await warehouseAPI.list()
        warehouses.value = res.data.list || []
      } catch (error) { console.error(error) }
    }
    
    const handleCreate = () => {
      Object.assign(form, { warehouse_id: '', check_type: 'full', check_date: new Date().toISOString().slice(0, 10), remark: '' })
      createVisible.value = true
    }
    
    const handleCreateSubmit = async () => {
      if (!formRef.value) return
      try {
        await formRef.value.validate()
        await inventoryCheckAPI.createOrder(form)
        ElMessage.success('创建成功')
        createVisible.value = false
        loadData()
      } catch (error) {
        if (error?.message) ElMessage.error(error.message)
        else console.error(error)
      }
    }
    
    const handleView = async (row) => {
      try {
        const res = await inventoryCheckAPI.getOrderDetail(row.id)
        const data = res.data
        ElMessageBox.alert(
          `<div style="line-height:2">
            <p><b>盘点单号：</b>${data.check_no || ''}</p>
            <p><b>仓库：</b>${data.warehouse_name || ''}</p>
            <p><b>盘点类型：</b>${data.check_type_name || data.check_type || ''}</p>
            <p><b>盘点日期：</b>${data.check_date || ''}</p>
            <p><b>状态：</b>${data.status_name || data.status || ''}</p>
            <p><b>物料项数：</b>${data.total_items || 0}</p>
            <p><b>备注：</b>${data.remark || '-'}</p>
          </div>`,
          '盘点单详情', { dangerouslyUseHTMLString: true, confirmButtonText: '关闭' }
        )
      } catch (error) {
        if (error !== 'cancel') ElMessage.error(error.response?.data?.detail || error.message || '加载详情失败')
      }
    }

    const handleInput = async (row) => {
      try {
        const res = await inventoryCheckAPI.getCheckItems(row.id)
        checkItems.value = res.data.list || []
        if (checkItems.value.length === 0) {
          ElMessage.warning('该盘点单没有待录入的物料')
          return
        }
        currentOrder.value = row
        inputVisible.value = true
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '加载盘点明细失败')
      }
    }

    const handleInputSubmit = async () => {
      try {
        const itemsData = checkItems.value.map(item => ({
          item_id: item.id,
          actual_quantity: item.actual_quantity ?? item.system_quantity ?? 0,
          difference_reason: item.difference_reason || '',
          remark: item.remark || '',
        }))
        await inventoryCheckAPI.inputCheckData(currentOrder.value.id, {
          check_order_id: currentOrder.value.id,
          items_data: itemsData,
        })
        ElMessage.success('保存成功')
        inputVisible.value = false
        loadData()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '保存失败')
      }
    }
    
    const handleSubmit = async (row) => {
      try {
        await ElMessageBox.confirm('提交后不能再修改盘点数据，是否继续？', '提示', { type: 'warning' })
        await inventoryCheckAPI.submitForReview(row.id)
        ElMessage.success('提交成功')
        loadData()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error(error.response?.data?.detail || error.message || '提交失败')
        }
      }
    }

    const handleCancel = async (row) => {
      try {
        await inventoryCheckAPI.cancelOrder(row.id)
        ElMessage.success('已作废')
        loadData()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '作废失败')
      }
    }
    
    const handleReview = (row) => {
      currentOrder.value = row
      Object.assign(reviewForm, { approved: true, review_comment: '' })
      reviewVisible.value = true
    }
    
    const handleReviewSubmit = async () => {
      try {
        await inventoryCheckAPI.reviewOrder(currentOrder.value.id, reviewForm)
        ElMessage.success('审核完成')
        reviewVisible.value = false
        loadData()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || error.message || '审核失败')
      }
    }
    
    const handleExecute = async (row) => {
      try {
        await ElMessageBox.confirm('执行后系统库存将按实盘数量调整，是否继续？', '提示', { type: 'warning' })
        await inventoryCheckAPI.executeAdjustment(row.id)
        ElMessage.success('库存调整执行成功')
        loadData()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error(error.response?.data?.detail || error.message || '执行失败')
        }
      }
    }
    
    const handleReset = () => {
      Object.assign(searchForm, { order_no: '', status: '' })
      loadData()
    }
    
    onMounted(() => { loadData(); loadWarehouses() })
    
    return {
      loading, createVisible, inputVisible, reviewVisible, formRef, tableData, warehouses, checkItems,
      searchForm, pagination, form, rules, reviewForm, currentOrder,
      getStatusType, getStatusName, loadData, handleCreate, handleCreateSubmit, handleView,
      handleInput, handleInputSubmit, handleSubmit, handleCancel, handleReview, handleReviewSubmit, handleExecute, handleReset
    }
  }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 20px; }
.el-pagination { margin-top: 20px; justify-content: flex-end; }
.text-danger { color: #f56c6c; font-weight: 600; }
</style>