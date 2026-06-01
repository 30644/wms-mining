<!-- 退料申请页面 -->
<view class="return-container">
  <!-- 物料信息 -->
  <view class="material-info-card" v-if="materialInfo">
    <view class="card-title">退料物资</view>
    <view class="info-row">
      <text class="label">物料编码：</text>
      <text class="value">{{ materialInfo.material_code }}</text>
    </view>
    <view class="info-row">
      <text class="label">物料名称：</text>
      <text class="value">{{ materialInfo.material_name }}</text>
    </view>
    <view class="info-row">
      <text class="label">规格型号：</text>
      <text class="value">{{ materialInfo.specification || '-' }}</text>
    </view>
    <view class="info-row">
      <text class="label">单位：</text>
      <text class="value">{{ materialInfo.unit }}</text>
    </view>
  </view>
  
  <!-- 退料表单 -->
  <view class="form-card">
    <view class="card-title">退料信息</view>
    
    <view class="form-item">
      <text class="required">*</text>
      <text class="label">退料数量</text>
      <view class="input-wrap">
        <input 
          class="input" 
          type="digit" 
          v-model="form.quantity" 
          placeholder="请输入退料数量"
        />
        <text class="unit">{{ materialInfo?.unit || '件' }}</text>
      </view>
    </view>
    
    <view class="form-item">
      <text class="required">*</text>
      <text class="label">退料原因</text>
      <textarea 
        class="textarea" 
        v-model="form.reason" 
        placeholder="请输入退料原因"
        maxlength="200"
      />
      <text class="word-count">{{ form.reason.length }}/200</text>
    </view>
    
    <view class="form-item">
      <text class="label">退料仓库</text>
      <picker 
        :range="warehouses" 
        range-key="warehouse_name"
        @change="onWarehouseChange"
      >
        <view class="picker">
          {{ selectedWarehouse?.warehouse_name || '请选择仓库' }}
        </view>
      </picker>
    </view>
    
    <view class="form-item">
      <text class="label">备注</text>
      <textarea 
        class="textarea" 
        v-model="form.remark" 
        placeholder="请输入备注信息（选填）"
        maxlength="100"
      />
    </view>
  </view>
  
  <!-- 提交按钮 -->
  <view class="submit-section">
    <button 
      class="submit-btn" 
      :loading="submitting" 
      @click="handleSubmit"
    >
      {{ submitting ? '提交中...' : '提交退料申请' }}
    </button>
  </view>
</view>
</template>

<script>
import { returnAPI, materialAPI, warehouseAPI } from '../../utils/api'
import { preventRepeatSubmit } from '../../utils/util'

export default {
  data() {
    return {
      materialInfo: null,
      warehouses: [],
      selectedWarehouse: null,
      form: {
        material_id: '',
        quantity: '',
        reason: '',
        warehouse_id: '',
        remark: ''
      },
      submitting: false
    }
  },
  
  onLoad(options) {
    if (options.material_id) {
      this.form.material_id = options.material_id
      this.loadMaterialInfo(options.material_id)
    }
    this.loadWarehouses()
  },
  
  methods: {
    // 加载物料信息
    async loadMaterialInfo(materialId) {
      try {
        const res = await materialAPI.getByCode(materialId)
        this.materialInfo = res
      } catch (e) {
        console.error(e)
      }
    },
    
    // 加载仓库列表
    async loadWarehouses() {
      try {
        const res = await warehouseAPI.list()
        this.warehouses = res || []
      } catch (e) {
        console.error(e)
      }
    },
    
    // 选择仓库
    onWarehouseChange(e) {
      const index = e.detail.value
      this.selectedWarehouse = this.warehouses[index]
      this.form.warehouse_id = this.selectedWarehouse.id
    },
    
    // 提交申请
    handleSubmit() {
      // 表单校验
      if (!this.form.material_id) {
        wx.showToast({ title: '请选择物料', icon: 'none' })
        return
      }
      
      if (!this.form.quantity || Number(this.form.quantity) <= 0) {
        wx.showToast({ title: '请输入有效的退料数量', icon: 'none' })
        return
      }
      
      if (!this.form.reason || this.form.reason.trim() === '') {
        wx.showToast({ title: '请输入退料原因', icon: 'none' })
        return
      }
      
      if (!this.form.warehouse_id) {
        wx.showToast({ title: '请选择退料仓库', icon: 'none' })
        return
      }
      
      // 二次确认
      wx.showModal({
        title: '确认提交',
        content: '确定要提交此退料申请吗？',
        success: (res) => {
          if (res.confirm) {
            this.doSubmit()
          }
        }
      })
    },
    
    // 执行提交
    doSubmit() {
      if (!preventRepeatSubmit(() => this.doSubmit())) return
      
      this.submitting = true
      
      returnAPI.create({
        material_id: this.form.material_id,
        quantity: Number(this.form.quantity),
        reason: this.form.reason,
        warehouse_id: this.form.warehouse_id,
        remark: this.form.remark || undefined
      }).then(() => {
        wx.showToast({ title: '提交成功', icon: 'success' })
        setTimeout(() => {
          wx.navigateBack()
        }, 1500)
      }).catch((e) => {
        console.error(e)
      }).finally(() => {
        this.submitting = false
      })
    }
  }
}
</script>

<style>
.return-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding: 20rpx;
  padding-bottom: 120rpx;
}

.material-info-card,
.form-card {
  background: #fff;
  border-radius: 12rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.card-title {
  font-size: 30rpx;
  font-weight: bold;
  color: #1a237e;
  margin-bottom: 20rpx;
  padding-bottom: 16rpx;
  border-bottom: 1rpx solid #f0f0f0;
}

.info-row {
  display: flex;
  font-size: 28rpx;
  line-height: 1.8;
}

.info-row .label {
  color: #999;
  width: 160rpx;
}

.info-row .value {
  color: #333;
  flex: 1;
}

.form-item {
  margin-bottom: 30rpx;
  position: relative;
}

.required {
  color: #f44336;
  margin-right: 4rpx;
}

.form-item .label {
  display: block;
  font-size: 28rpx;
  color: #333;
  margin-bottom: 12rpx;
}

.input,
.textarea {
  width: 100%;
  border: 2rpx solid #e0e0e0;
  border-radius: 8rpx;
  padding: 16rpx 20rpx;
  font-size: 28rpx;
  box-sizing: border-box;
}

.input {
  height: 72rpx;
}

.textarea {
  height: 120rpx;
  resize: none;
}

.input-wrap {
  display: flex;
  align-items: center;
}

.input-wrap .input {
  flex: 1;
}

.input-wrap .unit {
  margin-left: 16rpx;
  font-size: 28rpx;
  color: #666;
}

.word-count {
  position: absolute;
  right: 16rpx;
  bottom: 16rpx;
  font-size: 22rpx;
  color: #999;
}

.picker {
  height: 72rpx;
  border: 2rpx solid #e0e0e0;
  border-radius: 8rpx;
  padding: 16rpx 20rpx;
  font-size: 28rpx;
  color: #333;
}

.submit-section {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  background: #fff;
  padding: 20rpx;
  box-shadow: 0 -2rpx 10rpx rgba(0, 0, 0, 0.1);
}

.submit-btn {
  width: 100%;
  height: 88rpx;
  background: #1a237e;
  color: #fff;
  font-size: 32rpx;
  border-radius: 44rpx;
  line-height: 88rpx;
}
</style>