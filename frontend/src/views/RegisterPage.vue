<template>  
  <div class="register-container">  
    <el-form  
      ref="registerFormRef"  
      :model="registerForm"  
      :rules="rules"  
      class="register-form"  
    >  
      <h2>用户注册</h2>  
      <el-form-item prop="username">  
        <el-input  
          v-model="registerForm.username"  
          placeholder="用户名"  
          prefix-icon="User"  
        />  
      </el-form-item>  
      <el-form-item prop="email">  
        <el-input  
          v-model="registerForm.email"  
          placeholder="邮箱"  
          prefix-icon="Message"  
        />  
      </el-form-item>  
      <el-form-item prop="password">  
        <el-input  
          v-model="registerForm.password"  
          type="password"  
          placeholder="密码"  
          prefix-icon="Lock"  
          show-password  
        />  
      </el-form-item>  
      <el-form-item>  
        <el-button type="primary" style="width: 100%" @click="handleRegister">  
          注册  
        </el-button>  
      </el-form-item>  
      <div class="text-center">  
        <router-link to="/login">已有账号？去登录</router-link>  
      </div>  
    </el-form>  
  </div>  
</template>  
  
<script setup>  
import { ref, reactive } from 'vue'  
import { useRouter } from 'vue-router'  
import { ElMessage } from 'element-plus'  
import { registerApi } from '@/api/auth'  
  
const router = useRouter()  
const registerFormRef = ref(null)  
  
const registerForm = reactive({  
  username: '',  
  email: '',  
  password: ''  
})  
  
const rules = {  
  username: [  
    { required: true, message: '请输入用户名', trigger: 'blur' },  
    { min: 3, max: 50, message: '用户名长度在 3-50 个字符', trigger: 'blur' }  
  ],  
  email: [  
    { required: true, message: '请输入邮箱', trigger: 'blur' },  
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }  
  ],  
  password: [  
    { required: true, message: '请输入密码', trigger: 'blur' },  
    { min: 6, message: '密码长度至少 6 位', trigger: 'blur' }  
  ]  
}  
  
const handleRegister = async () => {  
  await registerFormRef.value.validate(async (valid) => {  
    if (valid) {  
      try {  
        await registerApi(registerForm)  
        ElMessage.success('注册成功，请登录')  
        router.push('/login')  
      } catch (error) {  
        ElMessage.error(error.response?.data?.detail || '注册失败')  
      }  
    }  
  })  
}  
</script>  
  
<style scoped lang="scss">  
.register-container {  
  display: flex;  
  justify-content: center;  
  align-items: center;  
  min-height: 100vh;  
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);  
}  
  
.register-form {  
  width: 400px;  
  padding: 40px;  
  background: #fff;  
  border-radius: 8px;  
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);  
  
  h2 {  
    text-align: center;  
    margin-bottom: 32px;  
    color: #303133;  
  }  
}  
  
.text-center {  
  text-align: center;  
  margin-top: 16px;  
}  
</style>  
