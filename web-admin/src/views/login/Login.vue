<template>
  <div class="login-container">
    <div class="login-bg">
      <div class="bg-shape bg-shape-1"></div>
      <div class="bg-shape bg-shape-2"></div>
      <div class="bg-shape bg-shape-3"></div>
    </div>
    <div class="login-box">
      <div class="login-header">
        <div class="logo-icon">
          <svg viewBox="0 0 48 48" width="48" height="48" fill="none">
            <rect x="4" y="20" width="10" height="24" rx="2" fill="#3b82f6" opacity="0.7"/>
            <rect x="19" y="12" width="10" height="32" rx="2" fill="#1a56db" opacity="0.9"/>
            <rect x="34" y="4" width="10" height="40" rx="2" fill="#1e40af"/>
            <path d="M24 6L6 18h36L24 6z" fill="#60a5fa" opacity="0.3"/>
          </svg>
        </div>
        <h1 class="title">矿山智能仓储系统</h1>
        <p class="subtitle">WMS 仓储管理平台</p>
      </div>
      <el-form ref="loginFormRef" :model="loginForm" :rules="rules" class="login-form">
        <el-form-item prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入用户名"
            size="large"
            clearable
          >
            <template #prefix>
              <el-icon><User /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            show-password
            @keyup.enter="handleLogin"
          >
            <template #prefix>
              <el-icon><Lock /></el-icon>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item style="margin-bottom: 8px;">
          <el-checkbox v-model="rememberPwd" label="记住密码" size="small" style="color: #64748b;" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" :loading="loading" class="login-button" @click="handleLogin">
            <span v-if="!loading">登 录</span>
            <span v-else>登录中...</span>
          </el-button>
        </el-form-item>
      </el-form>
      <div class="login-footer">
        <p>© 2026 矿山智能仓储系统</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useStore } from "@/stores";
import { ElMessage } from "element-plus";
import { authAPI } from "@/api/services";
import { User, Lock } from "@element-plus/icons-vue";

export default {
  name: "Login",
  components: { User, Lock },
  setup() {
    const router = useRouter();
    const store = useStore();
    const loginFormRef = ref(null);
    const loading = ref(false);
    const rememberPwd = ref(false);

    const loginForm = reactive({ username: "", password: "" });

    // 记住密码：从 localStorage 读取
    onMounted(() => {
      const saved = localStorage.getItem('wms_remember');
      if (saved) {
        try {
          const { u, p } = JSON.parse(saved);
          loginForm.username = u || '';
          loginForm.password = p || '';
          rememberPwd.value = true;
        } catch (e) {}
      }
    });

    const rules = {
      username: [{ required: true, message: "请输入用户名", trigger: "blur" }],
      password: [
        { required: true, message: "请输入密码", trigger: "blur" },
        { min: 6, message: "密码长度至少6位", trigger: "blur" },
      ],
    };

    const handleLogin = async () => {
      if (!loginFormRef.value) return;
      await loginFormRef.value.validate(async (valid) => {
        if (!valid) return;
        loading.value = true;
        try {
          const res = await authAPI.login(loginForm);
          const data = res.data;
          store.setToken(data.access_token);
          store.setUser({ id: data.user_id, username: data.username, real_name: data.real_name, role: data.role });
          // 记住密码
          if (rememberPwd.value) {
            localStorage.setItem('wms_remember', JSON.stringify({ u: loginForm.username, p: loginForm.password }));
          } else {
            localStorage.removeItem('wms_remember');
          }
          ElMessage.success("登录成功");
          router.push("/dashboard");
        } catch (error) {
          const msg = error.response?.data?.message || error.response?.data?.detail || error.message || "登录失败";
          ElMessage.error(msg);
        } finally {
          loading.value = false;
        }
      });
    };

    return { loginFormRef, loginForm, rules, loading, rememberPwd, handleLogin };
  },
};
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  background: #080c16;
}

/* 抽象背景形状 */
.login-bg { position: absolute; inset: 0; overflow: hidden; }
.bg-shape { position: absolute; border-radius: 50%; filter: blur(100px); opacity: 0.35; }
.bg-shape-1 {
  width: 560px; height: 560px;
  background: radial-gradient(circle, #4f7eff, #2449c8);
  top: -120px; left: -80px;
  animation: float 8s ease-in-out infinite;
}
.bg-shape-2 {
  width: 420px; height: 420px;
  background: radial-gradient(circle, #7c6ff7, #4a3fc4);
  bottom: -100px; right: -60px;
  animation: float 10s ease-in-out infinite reverse;
}
.bg-shape-3 {
  width: 320px; height: 320px;
  background: radial-gradient(circle, #4f7eff, #1e3a8a);
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  animation: float 12s ease-in-out infinite 2s;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(30px, -30px) scale(1.05); }
  66% { transform: translate(-20px, 20px) scale(0.95); }
}

.login-box {
  width: 420px;
  padding: 48px 40px;
  background: rgba(255,255,255,0.95);
  border-radius: 24px;
  box-shadow:
    0 32px 64px rgba(0,0,0,0.28),
    0 0 0 1px rgba(255,255,255,0.08) inset,
    0 0 0 1px rgba(0,0,0,0.04);
  position: relative;
  z-index: 1;
  backdrop-filter: blur(28px);
  -webkit-backdrop-filter: blur(28px);
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.logo-icon {
  margin-bottom: 16px;
  display: flex;
  justify-content: center;
}

.title {
  font-size: 22px;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 6px;
  letter-spacing: 1px;
}

.subtitle {
  font-size: 14px;
  color: #64748b;
  letter-spacing: 2px;
}

.login-form {
  margin-top: 8px;
}

.login-form :deep(.el-input__wrapper) {
  border-radius: 8px;
  padding: 4px 12px;
  box-shadow: 0 0 0 1px #e2e8f0 inset;
  transition: box-shadow 0.2s;
}
.login-form :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #94a3b8 inset;
}
.login-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px #4f7eff inset !important;
}
.login-form :deep(.el-input__inner) {
  height: 42px;
}
.login-form :deep(.el-input__prefix) {
  font-size: 18px;
  color: #94a3b8;
}

.login-button {
  width: 100%;
  height: 44px;
  font-size: 15px;
  font-weight: 600;
  border-radius: 8px;
  letter-spacing: 4px;
  margin-top: 8px;
}

.login-footer {
  margin-top: 28px;
  text-align: center;
  color: #94a3b8;
  font-size: 12px;
}
</style>
