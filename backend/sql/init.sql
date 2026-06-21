CREATE DATABASE IF NOT EXISTS pet_crm_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE pet_crm_db;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  real_name VARCHAR(50),
  phone VARCHAR(20),
  role VARCHAR(20) DEFAULT 'staff',
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS customers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  phone VARCHAR(20),
  address VARCHAR(255),
  email VARCHAR(100),
  remark TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  owner_id INT,
  name VARCHAR(50) NOT NULL,
  breed VARCHAR(50),
  species VARCHAR(20) DEFAULT 'dog',
  gender VARCHAR(10),
  birthday DATE,
  weight DECIMAL(5,2),
  color VARCHAR(30),
  character_note TEXT,
  diet_note TEXT,
  medical_note TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (owner_id) REFERENCES customers(id)
);

CREATE TABLE IF NOT EXISTS health_records (
  id INT AUTO_INCREMENT PRIMARY KEY,
  pet_id INT,
  record_type VARCHAR(20) NOT NULL,
  record_date DATE NOT NULL,
  next_date DATE,
  description TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (pet_id) REFERENCES pets(id)
);

CREATE TABLE IF NOT EXISTS kennels (
  id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(20) NOT NULL UNIQUE,
  size VARCHAR(20) DEFAULT 'medium',
  status VARCHAR(20) DEFAULT 'available',
  remark TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS staff (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  phone VARCHAR(20),
  role VARCHAR(20) DEFAULT 'caretaker',
  hire_date DATE,
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS boardings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  pet_id INT,
  kennel_id INT,
  check_in DATETIME NOT NULL,
  check_out DATETIME,
  daily_fee DECIMAL(10,2) DEFAULT 0,
  status VARCHAR(20) DEFAULT 'checked_in',
  total_fee DECIMAL(10,2) DEFAULT 0,
  remark TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (pet_id) REFERENCES pets(id),
  FOREIGN KEY (kennel_id) REFERENCES kennels(id)
);

CREATE TABLE IF NOT EXISTS daily_cares (
  id INT AUTO_INCREMENT PRIMARY KEY,
  boarding_id INT,
  care_date DATE NOT NULL,
  food_status VARCHAR(20),
  poop_status VARCHAR(20),
  mood VARCHAR(20),
  photo_url VARCHAR(255),
  note TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (boarding_id) REFERENCES boardings(id)
);

CREATE TABLE IF NOT EXISTS training_courses (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  category VARCHAR(50),
  duration_minutes INT DEFAULT 45,
  session_count INT DEFAULT 1,
  price DECIMAL(10,2) DEFAULT 0,
  description TEXT,
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS training_orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  pet_id INT,
  course_id INT,
  trainer_id INT,
  total_sessions INT DEFAULT 0,
  used_sessions INT DEFAULT 0,
  amount DECIMAL(10,2) DEFAULT 0,
  status VARCHAR(20) DEFAULT 'active',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (pet_id) REFERENCES pets(id),
  FOREIGN KEY (course_id) REFERENCES training_courses(id),
  FOREIGN KEY (trainer_id) REFERENCES staff(id)
);

CREATE TABLE IF NOT EXISTS training_sessions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT,
  trainer_id INT,
  session_date DATETIME NOT NULL,
  duration_minutes INT DEFAULT 45,
  content TEXT,
  effect TEXT,
  status VARCHAR(20) DEFAULT 'scheduled',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (order_id) REFERENCES training_orders(id),
  FOREIGN KEY (trainer_id) REFERENCES staff(id)
);

CREATE TABLE IF NOT EXISTS products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  category VARCHAR(50),
  price DECIMAL(10,2) DEFAULT 0,
  stock INT DEFAULT 0,
  unit VARCHAR(20),
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sale_orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT,
  total_amount DECIMAL(10,2) DEFAULT 0,
  paid_amount DECIMAL(10,2) DEFAULT 0,
  status VARCHAR(20) DEFAULT 'unpaid',
  remark TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE IF NOT EXISTS sale_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT,
  product_id INT,
  quantity INT DEFAULT 1,
  unit_price DECIMAL(10,2) DEFAULT 0,
  FOREIGN KEY (order_id) REFERENCES sale_orders(id),
  FOREIGN KEY (product_id) REFERENCES products(id)
);

CREATE TABLE IF NOT EXISTS member_wallets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT NOT NULL UNIQUE,
  balance DECIMAL(12,2) DEFAULT 0,
  is_frozen TINYINT(1) DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS wallet_transactions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  wallet_id INT NOT NULL,
  customer_id INT NOT NULL,
  type VARCHAR(20) NOT NULL,
  amount DECIMAL(12,2) NOT NULL,
  direction VARCHAR(10) NOT NULL,
  balance_after DECIMAL(12,2) NOT NULL,
  related_order_id INT,
  related_transaction_id INT,
  operator_id INT,
  remark TEXT,
  is_reversed TINYINT(1) DEFAULT 0,
  reversed_by_id INT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (wallet_id) REFERENCES member_wallets(id) ON DELETE RESTRICT,
  FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE RESTRICT,
  FOREIGN KEY (related_order_id) REFERENCES sale_orders(id) ON DELETE SET NULL,
  FOREIGN KEY (related_transaction_id) REFERENCES wallet_transactions(id) ON DELETE RESTRICT,
  FOREIGN KEY (operator_id) REFERENCES users(id) ON DELETE SET NULL,
  FOREIGN KEY (reversed_by_id) REFERENCES wallet_transactions(id) ON DELETE RESTRICT
);

-- seed
INSERT INTO users (username, password_hash, real_name, role) VALUES
('admin', '$2b$12$K0ByB.6YI2/OYrB4fQOYLe6QdRg6XnYlYqYqYqYqYqYqYqYqYqYqY', '管理员', 'admin'),
('staff', '$2b$12$K0ByB.6YI2/OYrB4fQOYLe6QdRg6XnYlYqYqYqYqYqYqYqYqYqYqY', '店员', 'staff')
ON DUPLICATE KEY UPDATE username=username;

INSERT INTO kennels (code, size, status) VALUES
('A01', 'small', 'available'), ('A02', 'medium', 'available'), ('A03', 'large', 'available'),
('B01', 'small', 'available'), ('B02', 'medium', 'available')
ON DUPLICATE KEY UPDATE code=code;

INSERT INTO staff (name, phone, role) VALUES
('王教练', '13800001111', 'trainer'),
('李护理', '13800002222', 'caretaker')
ON DUPLICATE KEY UPDATE name=name;

INSERT INTO training_courses (name, category, duration_minutes, session_count, price, description) VALUES
('基础服从', 'obedience', 45, 10, 1200, '坐下、握手、召回等基础指令'),
('定点排便', 'toilet', 30, 8, 800, '室内定点排便训练'),
('社交脱敏', 'social', 45, 6, 900, '适应陌生人、宠物和环境')
ON DUPLICATE KEY UPDATE name=name;

INSERT INTO products (name, category, price, stock, unit) VALUES
('皇家狗粮 2kg', 'food', 168, 20, '袋'),
('冻干鸡肉粒', 'snack', 45, 50, '罐'),
('宠物沐浴露', 'daily', 68, 15, '瓶')
ON DUPLICATE KEY UPDATE name=name;
