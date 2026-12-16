CREATE DATABASE IF NOT EXISTS email_assistant;

USE email_assistant;

CREATE TABLE IF NOT EXISTS important_sources (
    id INT AUTO_INCREMENT PRIMARY KEY,
    source_type ENUM('SENDER', 'DOMAIN') NOT NULL,
    source_value VARCHAR(320) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_source (source_type, source_value)
);

CREATE TABLE IF NOT EXISTS emails (
    id INT AUTO_INCREMENT PRIMARY KEY,
    gmail_message_id VARCHAR(255) NOT NULL UNIQUE,
    gmail_thread_id VARCHAR(255),
    sender_name VARCHAR(255),
    sender_email VARCHAR(320) NOT NULL,
    subject TEXT,
    email_snippet TEXT,
    summary TEXT,
    draft_reply LONGTEXT,

    status ENUM(
        'DETECTED',
        'PENDING_APPROVAL',
        'APPROVED',
        'REJECTED',
        'SENT',
        'IGNORED',
        'FAILED'
    ) DEFAULT 'DETECTED',

    received_at DATETIME,
    notified_at DATETIME,
    approved_at DATETIME,
    replied_at DATETIME,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    INDEX index_email_status (status),
    INDEX index_sender_email (sender_email)
);

CREATE TABLE IF NOT EXISTS approval_actions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email_id INT NOT NULL,
    action_type ENUM(
        'APPROVE',
        'REJECT',
        'EDIT',
        'INVALID'
    ) NOT NULL,
    whatsapp_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_approval_email
        FOREIGN KEY (email_id)
        REFERENCES emails(id)
        ON DELETE CASCADE
);