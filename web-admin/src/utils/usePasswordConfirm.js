import { ElMessageBox, ElMessage } from 'element-plus'
import { authAPI } from '@/api/services'

export function usePasswordConfirm() {
  const confirmWithPassword = async (actionDescription) => {
    const raw = localStorage.getItem('wms_user')
    if (!raw) return true
    try {
      const user = JSON.parse(raw)
      if (user.role !== 'super_admin') return true
    } catch {
      return true
    }

    try {
      const { value: password } = await ElMessageBox.prompt(
        `此操作${actionDescription}，请输入当前登录密码确认`,
        '安全确认',
        {
          confirmButtonText: '确认',
          cancelButtonText: '取消',
          inputType: 'password',
          inputPlaceholder: '请输入当前登录密码',
          inputValidator: (val) => !!val || '请输入密码',
        }
      )
      const res = await authAPI.verifyPassword({ password })
      if (res.data?.valid) {
        return true
      } else {
        ElMessage.error('密码验证失败')
        return false
      }
    } catch {
      return false
    }
  }

  return { confirmWithPassword }
}
