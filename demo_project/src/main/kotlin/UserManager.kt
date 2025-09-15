package com.example.app

class UserManager {
    private var currentUser: User? = null
    private val userRepository = UserRepository()
    
    fun loginUser(username: String, password: String): Boolean {
        val user = userRepository.authenticate(username, password)
        if (user != null) {
            currentUser = user
            updateUserPreferences(user)
            return true
        }
        return false
    }
    
    fun getCurrentUser(): User? = currentUser
    
    private fun updateUserPreferences(user: User) {
        // Update user preferences
        user.preferences.lastLogin = System.currentTimeMillis()
        user.preferences.loginCount++
    }
    
    fun logout() {
        currentUser?.let { user ->
            userRepository.saveUserData(user)
        }
        currentUser = null
    }
}
