<!-- 扫码入库页面（增强版） -->
<view class="scan-inbound-container">
  <!-- 会话信息栏 -->
  <view class="session-bar" v-if="sessionNo">
    <text class="session-text">当前会话: {{ sessionNo }} | 已扫 {{ itemCount }} 件</text>
    <text class="session-close" @click="submitSession">结束会话</text>
  </view>

  <view class="section">
    <view class="section-title">扫码入库</view>
    <view class="scan-row">
      <view class="label-block">
        <text class="field-label">物资编码</text>
        <input
          class="field-input"
          v-model="materialCode"
          placeholder="扫码或手动输入物资编码"
          placeholder-style="color:#bbb"
        />
      </view>
      <button class="scan-btn" @click="handleScanMaterial">扫码</button>
    </view>
    <view class="info-row" v-if="materialName">
      <text class="info-label">物资名称：</text>
      <text class="info-value">{{ materialName }}</text>
    </view>
    <view class="info-row" v-if="materialSpec">
      <text class="info-label">规格型号：</text>
      <text class="info-value">{{ materialSpec }}</text>
    </view>
    <view class="info-row" v-if="materialUnit">
      <text class="info-label">单位：</text>
      <text class="info-value">{{ materialUnit }}</text>
    </view>
  </view>

  <view class="section">
    <view class="section-title">仓库选择</view>
    <view class="form-item">
      <text class="field-label">目标仓库</text>
      <picker
        mode="selector"
        :range="warehouseList"
        range-key="name"
        @change="handleWarehouseChange"
      >
        <view class="picker">
          {{ selectedWarehouse?.name || '请选择目标仓库' }}
        </view>
      </picker>
    </view>
  </view>
  <view class="section">
    <view class="section-title">库位选择</view>
    <view class="scan-row">
      <view class="label-block">
        <text class="field-label">库位编码</text>
        <input
          class="field-input"
          v-model="locationCode"
          placeholder="扫码或输入库位编码"
          placeholder-style="color:#bbb"
        />
      </view>
      <button class="scan-btn" @click="handleScanLocation">扫码</button>
    </view>
    <view class="recommend-title">推荐库位（根据物资名称推荐）</view>
    <scroll-view class="recommend-list" scroll-y>
      <view
        class="recommend-item"
        v-for="item in recommendedLocations"
        :key="item.id"
        :class="{ selected: item.code === locationCode }"
        @click="selectLocation(item)"
      >
        <view>
          <text class="location-code">{{ item.code }}</text>
          <text class="location-desc">{{ item.warehouse_name || '默认仓库' }}</text>
        </view>
        <text class="select-text">选择</text>
      </view>
      <view class="empty" v-if="!recommendedLocations.length">
        <text>暂无推荐库位，请扫码或输入库位编码</text>
      </view>
    </scroll-view>
  </view>

  <view class="section">
    <view class="section-title">入库信息</view>
    <view class="field-row">
      <text class="field-label">入库类型</text>
      <picker mode="selector" :range="inboundTypeList" range-key="label" @change="handleTypeChange">
        <view class="picker">
          {{ inboundTypeList.find(t => t.value === inboundType)?.label || '采购入库' }}
        </view>
      </picker>
    </view>
    <view class="field-row">
      <text class="field-label">入库数量</text>
      <input
        class="field-input"
        type="number"
        v-model="quantity"
        placeholder="请输入入库数量"
        placeholder-style="color:#bbb"
      />
    </view>
    <view class="field-row">
      <text class="field-label">供应商</text>
      <input
        class="field-input"
        v-model="supplier"
        placeholder="请输入供应商"
        placeholder-style="color:#bbb"
      />
    </view>
    <view class="field-row">
      <text class="field-label">批次信息</text>
      <input
        class="field-input"
        v-model="batchInfo"
        placeholder="请输入批次信息"
        placeholder-style="color:#bbb"
      />
    </view>
    <view class="field-row">
      <text class="field-label">采购单号</text>
      <input
        class="field-input"
        v-model="procurementOrderNo"
        placeholder="请输入采购单号"
        placeholder-style="color:#bbb"
      />
    </view>
  </view>

  <button class="submit-btn" :disabled="submitting" @click="submitInbound">
    {{ submitting ? '提交中...' : '确认入库' }}
  </button>
</view>
</template>

<script>
import { materialAPI, warehouseAPI, scanInboundAPI } from '../../utils/api'

export default {
  data() {
    return {
      materialCode: '',
      materialName: '',
      materialSpec: '',
      materialUnit: '',
      warehouseId: '',
      warehouseList: [],
      selectedWarehouse: null,
      locationCode: '',
      recommendedLocations: [],
      quantity: '',
      supplier: '',
      batchInfo: '',
      procurementOrderNo: '',
      inboundType: 'procurement',
      inboundTypeList: [
        { value: 'procurement', label: '采购入库' },
        { value: 'transfer_in', label: '调拨入库' },
        { value: 'return', label: '退库入库' },
        { value: 'inventory_gain', label: '盘盈入库' },
      ],
      sessionId: null,
      sessionNo: '',
      itemCount: 0,
      lastInboundNo: '',
      submitting: false
    }
  },

  onLoad() {
    this.loadWarehouses()
  },
  methods: {
    async handleScanMaterial() {
      wx.scanCode({
        success: async (res) => {
          this.materialCode = res.result
          await this.loadMaterialByCode(res.result)
        }
      })
    },

    async loadMaterialByCode(code) {
      if (!code) return
      wx.showLoading({ title: '加载物资信息...' })
      try {
        const res = await materialAPI.getByCode(code)
        if (res) {
          this.materialName = res.name || ''
          this.materialSpec = res.specification || ''
          this.materialUnit = res.unit || ''
          await this.loadRecommendedLocations(this.materialName)
        }
      } catch (error) {
        console.error(error)
        wx.showToast({ title: '物资信息加载失败', icon: 'none' })
      } finally {
        wx.hideLoading()
      }
    },

    handleScanLocation() {
      wx.scanCode({
        success: (res) => {
          this.locationCode = res.result
        }
      })
    },

    async loadRecommendedLocations(keyword) {
      if (!keyword) {
        this.recommendedLocations = []
        return
      }
      try {
        const params = {
          keyword,
          is_active: true,
          limit: 20,
          warehouse_id: this.warehouseId || undefined
        }
        const res = await warehouseAPI.getLocations(params)
        this.recommendedLocations = (res?.items || []).map((item) => ({
          ...item,
          warehouse_name: item.warehouse_name || item.warehouse_name || ''
        }))
      } catch (e) {
        console.error(e)
        this.recommendedLocations = []
      }
    },

    selectLocation(item) {
      this.locationCode = item.code
    },

    async loadWarehouses() {
      try {
        const res = await warehouseAPI.list({ skip: 0, limit: 999 })
        this.warehouseList = res?.items || []
      } catch (e) {
        console.error(e)
      }
    },

    handleWarehouseChange(e) {
      const index = e.detail.value
      this.selectedWarehouse = this.warehouseList[index]
      this.warehouseId = this.selectedWarehouse?.id || ''
      this.locationCode = ''
      this.loadRecommendedLocations(this.materialName)
    },

    handleTypeChange(e) {
      const index = e.detail.value
      this.inboundType = this.inboundTypeList[index]?.value || 'procurement'
    },

    async submitInbound() {
      if (!this.materialCode) {
        wx.showToast({ title: '请先扫码或输入物资编码', icon: 'none' })
        return
      }
      if (!this.selectedWarehouse) {
        wx.showToast({ title: '请选择目标仓库', icon: 'none' })
        return
      }
      if (!this.locationCode) {
        wx.showToast({ title: '请选择或扫码库位编码', icon: 'none' })
        return
      }
      if (!this.quantity || Number(this.quantity) <= 0) {
        wx.showToast({ title: '请输入有效入库数量', icon: 'none' })
        return
      }

      this.submitting = true
      try {
        const res = await scanInboundAPI.enhancedSubmit({
          material_code: this.materialCode,
          location_code: this.locationCode,
          warehouse_id: this.warehouseId,
          quantity: Number(this.quantity),
          inbound_type: this.inboundType,
          supplier: this.supplier || undefined,
          batch_info: this.batchInfo || undefined,
          procurement_order_no: this.procurementOrderNo || undefined,
          session_id: this.sessionId || undefined
        })
        if (res?.session) {
          this.sessionId = res.session.id
          this.sessionNo = res.session.session_no
          this.itemCount = res.session.total_items || 0
        }
        this.lastInboundNo = res?.order?.inbound_no || ''
        this.clearForm()
        wx.showModal({
          title: '入库成功',
          content: `已入库，当前会话已扫 ${this.itemCount} 件\n继续扫码？`,
          success: (r) => {
            if (r.confirm) {
              // 继续扫码 - 保持页面，自动聚焦
            } else {
              wx.navigateBack()
            }
          }
        })
      } catch (error) {
        console.error(error)
        wx.showToast({ title: '入库失败', icon: 'none' })
      } finally {
        this.submitting = false
      }
    },

    clearForm() {
      this.materialCode = ''
      this.materialName = ''
      this.materialSpec = ''
      this.materialUnit = ''
      this.locationCode = ''
      this.recommendedLocations = []
      this.quantity = ''
      this.supplier = ''
      this.batchInfo = ''
      this.procurementOrderNo = ''
    },

    async submitSession() {
      if (!this.sessionId) return
      wx.showLoading({ title: '提交中...' })
      try {
        await scanInboundAPI.submitSession(this.sessionId)
        wx.showToast({ title: '会话已结束', icon: 'success' })
        this.sessionId = null
        this.sessionNo = ''
        this.itemCount = 0
        setTimeout(() => wx.navigateBack(), 1000)
      } catch (e) {
        wx.showToast({ title: '提交失败', icon: 'none' })
      } finally {
        wx.hideLoading()
      }
    }
  }
}
</script>

<style>
.scan-inbound-container {
  min-height: 100vh;
  background: #f5f5f5;
  padding-bottom: 40rpx;
}

.section {
  background: #fff;
  margin: 20rpx;
  border-radius: 16rpx;
  padding: 24rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: bold;
  color: #1a237e;
  margin-bottom: 20rpx;
  padding-left: 10rpx;
  border-left: 6rpx solid #1a237e;
}

.scan-row,
.field-row {
  display: flex;
  align-items: center;
  margin-bottom: 20rpx;
}

.label-block {
  flex: 1;
}

.field-label {
  display: block;
  font-size: 26rpx;
  color: #666;
  margin-bottom: 12rpx;
}

.field-input {
  width: 100%;
  height: 72rpx;
  padding: 0 20rpx;
  border: 2rpx solid #e0e0e0;
  border-radius: 12rpx;
  font-size: 28rpx;
}

.scan-btn {
  width: 170rpx;
  height: 72rpx;
  margin-left: 16rpx;
  background: #1a237e;
  color: #fff;
  font-size: 28rpx;
  border-radius: 12rpx;
}

.info-row {
  display: flex;
  margin-bottom: 12rpx;
}

.info-label {
  width: 120rpx;
  font-size: 26rpx;
  color: #999;
}

.info-value {
  font-size: 26rpx;
  color: #333;
}

.recommend-title {
  font-size: 26rpx;
  color: #333;
  margin-bottom: 16rpx;
}

.recommend-list {
  max-height: 260rpx;
}

.recommend-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18rpx 20rpx;
  border: 1rpx solid #f0f0f0;
  border-radius: 12rpx;
  margin-bottom: 14rpx;
}

.recommend-item.selected {
  border-color: #1a237e;
  background: #e8eaf6;
}

.location-code {
  font-size: 28rpx;
  color: #333;
  font-weight: bold;
}

.location-desc {
  font-size: 24rpx;
  color: #999;
  margin-top: 8rpx;
  display: block;
}

.select-text {
  font-size: 24rpx;
  color: #1a237e;
}

.empty {
  padding: 24rpx;
  text-align: center;
}

.empty text {
  font-size: 24rpx;
  color: #999;
}

.session-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 20rpx;
  padding: 16rpx 20rpx;
  background: #e8eaf6;
  border-radius: 12rpx;
}
.session-text {
  font-size: 26rpx;
  color: #1a237e;
}
.session-close {
  font-size: 26rpx;
  color: #f44336;
  padding: 4rpx 12rpx;
  border: 1rpx solid #f44336;
  border-radius: 8rpx;
}
.submit-btn {
  margin: 0 20rpx;
  width: calc(100% - 40rpx);
  height: 84rpx;
  line-height: 84rpx;
  background: #1a237e;
  color: #fff;
  border-radius: 42rpx;
  text-align: center;
  font-size: 32rpx;
}
</style>