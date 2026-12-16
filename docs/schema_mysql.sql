-- ============================================================================
-- KiranaGuard MySQL Auth Database Schema (kiranaguard_auth)
-- Run in MySQL Workbench / CLI, or let src/server/auth.py auto-initialize tables.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS kiranaguard_auth
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE kiranaguard_auth;

-- Optional app user (adjust password as needed and set MYSQL_PASSWORD in .env):
-- CREATE USER IF NOT EXISTS 'kirana_app'@'127.0.0.1' IDENTIFIED BY 'your_password';
-- CREATE USER IF NOT EXISTS 'kirana_app'@'localhost' IDENTIFIED BY 'your_password';
-- GRANT ALL PRIVILEGES ON kiranaguard_auth.* TO 'kirana_app'@'127.0.0.1';
-- GRANT ALL PRIVILEGES ON kiranaguard_auth.* TO 'kirana_app'@'localhost';
-- FLUSH PRIVILEGES;

-- 1. Registered Users
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(80) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  shop_id VARCHAR(40) NOT NULL,
  role ENUM('owner', 'staff') NOT NULL DEFAULT 'staff',
  password_hash VARCHAR(255) NOT NULL,
  terms_accepted TINYINT(1) NOT NULL DEFAULT 0,
  terms_version VARCHAR(20) NULL,
  terms_accepted_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_users_shop_id (shop_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Gmail Permission Access Allowlist
CREATE TABLE IF NOT EXISTS allowed_emails (
  email VARCHAR(120) PRIMARY KEY,
  shop_id VARCHAR(40) NOT NULL,
  permission_status ENUM('approved', 'read_only', 'pending', 'revoked') NOT NULL DEFAULT 'pending',
  is_allowed BOOLEAN NOT NULL DEFAULT FALSE,
  gmail_permission_granted TINYINT(1) NOT NULL DEFAULT 0,
  granted_at DATETIME NULL,
  INDEX idx_allowed_shop (shop_id, permission_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Sign-in Audit Trail
CREATE TABLE IF NOT EXISTS login_history (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(120) NOT NULL,
  success TINYINT(1) NOT NULL,
  device_info VARCHAR(255) NULL,
  ip_address VARCHAR(45) NULL,
  logged_in_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_login_email_time (email, logged_in_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Multi-Device Active Sessions
CREATE TABLE IF NOT EXISTS sessions (
  token VARCHAR(128) PRIMARY KEY,
  user_id INT NOT NULL,
  device_name VARCHAR(80) NOT NULL,
  ip_address VARCHAR(45) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  last_seen_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expires_at DATETIME NOT NULL,
  INDEX idx_sessions_user_id (user_id),
  CONSTRAINT fk_sessions_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Inspection Queries
-- ============================================================================
SHOW TABLES;

SELECT u.id, u.full_name, u.email, u.shop_id, u.role, a.permission_status, a.is_allowed, u.terms_version
FROM users u
LEFT JOIN allowed_emails a ON a.email = u.email;

SELECT id, email, success, device_info, ip_address, logged_in_at
FROM login_history
ORDER BY logged_in_at DESC
LIMIT 25;

SELECT s.device_name, s.ip_address, u.email, s.last_seen_at, s.expires_at
FROM sessions s
JOIN users u ON u.id = s.user_id;
