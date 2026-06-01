<!-- 登录页面 -->
<view class="login-container">
  <view class="login-header">
    <image class="logo" src="/assets/logo.png" mode="aspectFit" />
    <text class="title">矿山智能仓储</text>
    <text class="subtitle">WMS管理系统</text>
  </view>
  
  <view class="login-form">
    <view class="form-item">
      <text class="label">用户名</text>
      <input 
        class="input" 
        v-model="form.username" 
        placeholder="请输入用户名" 
        adjust-position
      />
    </view>
    
    <view class="form-item">
      <text class="label">密码</text>
      <input 
        class="input" 
        v-model="form.password" 
        type="password" 
        placeholder="请输入密码" 
        adjust-position
      />
    </view>
    
    <button 
      class="login-btn" 
      :loading="loading" 
      @click="handleLogin"
    >
      {{ loading ? '登录中...' : '登录' }}
    </button>
  </view>
  
  <view class="login-footer">
    <text>适用于车间技术员、一线人员</text>
  </view>
</view>
</template>

<script>
import { authAPI } from '../../utils/api'

export default {
  data() {
    return {
      form: {
        username: '',
        password: ''
      },
      loading: false
    }
  },
  
  onLoad() {
    // 如果已登录，直接跳转首页
    const token = wx.getStorageSync('wms_token')
    if (token) {
      wx.switchTab({ url: '/pages/index/index' })
    }
  },
  
  methods: {
    async handleLogin() {
      const { username, password } = this.form
      
      // 表单校验
      if (!username) {
        wx.showToast({ title: '请输入用户名', icon: 'none' })
        return
      }
      if (!password) {
        wx.showToast({ title: '请输入密码', icon: 'none' })
        return
      }
      
      this.loading = true
      
      try {
        const res = await authAPI.login({
          username,
          password
        })
        
        // 保存登录信息
        const app = getApp()
        app.loginSuccess(res.token, res.user)
        
        wx.showToast({ title: '登录成功', icon: 'success' })
        
        // 跳转到首页
        setTimeout(() => {
          wx.switchTab({ url: '/pages/index/index' })
        }, 1000)
        
      } catch (error) {
        console.error('登录失败:', error)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style>
.login-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #1a237e 0%, #283593 100%);
  padding: 60rpx 40rpx;
  display: flex;
  flex-direction: column;
}

.login-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 80rpx;
}

.logo {
  width: 160rpx;
  height: 160rpx;
  margin-bottom: 30rpx;
}

.title {
  font-size: 48rpx;
  color: #fff;
  font-weight: bold;
  margin-bottom: 10rpx;
}

.subtitle {
  font-size: 28rpx;
  color: rgba(255, 255, 255, 0.8);
}

.login-form {
  background: #fff;
  border-radius: 16rpx;
  padding: 60rpx 40rpx;
  box-shadow: 0 8rpx 32rpx rgba(0, 0, 0, 0.1);
}

.form-item {
  margin-bottom: 40rpx;
}

.label {
  display: block;
  font-size: 28rpx;
  color: #333;
  margin-bottom: 16rpx;
}

.input {
  width: 100%;
  height: 80rpx;
  padding: 0 20rpx;
  border: 2rpx solid #e0e0e0;
  border-radius: 8rpx;
  font-size: 28rpx;
}

.login-btn {
  width: 100%;
  height: 88rpx;
  background: #1a237e;
  color: #fff;
  font-size: 32rpx;
  border-radius: 44rpx;
  margin-top: 40rpx;
}

.login-footer {
  text-align: center;
  margin-top: 60rpx;
}

.login-footer text {
  font-size: 24rpx;
  color: rgba(255, 255, 255, 0.6);
}
</style>