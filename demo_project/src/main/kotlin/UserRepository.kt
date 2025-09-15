package com.example.app

class UserRepository {
    private val users = mutableMapOf<String, User>()
    
    fun authenticate(username: String, password: String): User? {
        // Simulate authentication
        return users[username]?.takeIf { 
            validatePassword(it, password) 
        }
    }
    
    fun saveUserData(user: User) {
        users[user.username] = user
        // Simulate saving to database
    }
    
    private fun validatePassword(user: User, password: String): Boolean {
        // Simple password validation (not secure, just for demo)
        return password.length >= 6
    }
    
    fun createUser(username: String, email: String): User {
        val user = User(
            id = generateUserId(),
            username = username,
            email = email
        )
        users[username] = user
        return user
    }
    
    private fun generateUserId(): String {
        return "user_${System.currentTimeMillis()}"
    }
}
