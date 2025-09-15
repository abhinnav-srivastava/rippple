package com.example.app

data class User(
    val id: String,
    val username: String,
    val email: String,
    val preferences: UserPreferences = UserPreferences()
)

data class UserPreferences(
    var lastLogin: Long = 0L,
    var loginCount: Int = 0,
    var theme: String = "light",
    var notifications: Boolean = true
)
