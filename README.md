# PortWitness
PortWitness

Hardware-Level USB Device Verification and Security System

 Overview

PortWitness is a hardware-assisted USB security system designed to identify, verify, and monitor USB devices connected to a computer.

The system uses an ESP32 microcontroller to facilitate USB device verification through serial communication with a host computer. It checks device information against a predefined whitelist and determines whether a connected USB device is trusted, requires caution, or is unknown.

PortWitness aims to provide an additional layer of security by helping prevent unauthorized USB devices from accessing a system.

Problem Statement

USB devices are widely used for data transfer and connectivity. However, unauthorized or unknown USB devices can introduce security risks, including data theft, malware transmission, and unauthorized access.

Traditional systems may not provide a simple, centralized mechanism to identify and manage trusted USB devices.

PortWitness addresses this challenge through device identification, whitelist-based verification, event logging, and administrator-controlled approval.

Key Features

- USB Device Identification: Collects device information for verification.
- Whitelist-Based Authentication: Checks connected USB devices against registered device records.
- Device Classification: Identifies devices based on their verification status.
- Access Control: Helps prevent unauthorized USB devices from being used.
- Event Logging: Records USB connection events and verification results.
- Admin Dashboard: Provides an interface for monitoring and managing USB device approvals.
- Device Approval: Allows administrators to review and approve previously blocked devices.

How It Works

1. A USB device is connected to the host computer.
2. The ESP32 communicates with the host system through USB serial communication.
3. Device information is collected and processed by the application.
4. The device information is checked against the registered whitelist.
5. The system determines the device's verification status.
6. The application displays the corresponding status to the user.
7. Connection and verification events are recorded in the database.
8. Administrators can review device records and approve devices through the dashboard.

System Architecture

Hardware Layer

- ESP32 Microcontroller
- USB Connection
- Host Computer

Software Layer

- Python
- Flask
- Serial Communication
- SQL Database

Application Layer

- Device Verification Logic
- Whitelist Management
- USB Event Logging
- Admin Dashboard

Technologies Used

Category| Technology
Microcontroller| ESP32
Programming Language| Python
Hardware Programming| Arduino IDE
Backend Framework| Flask
Database| SQL
Communication| USB Serial Communication
Development Environment| VS Code
Version Control| Git & GitHub

Project Structure

PortWitness/
│
├── agent.py
├── dashboard.py
├── Portwitness Esp32.ino
├── SQL DATABASE
├── README.md
│
└── .git/

File| Description
"agent.py"| Handles the host-side device verification logic.
"dashboard.py"| Contains the administrator dashboard application.
"Portwitness Esp32.ino"| ESP32 firmware.
"SQL DATABASE"| Contains the database schema and SQL queries.
"README.md"| Project documentation.

Database Structure

PortWitness uses a database to maintain trusted USB device records and connection logs.

1. Whitelist Table

Stores information about approved USB devices.

- Device ID
- Serial Number
- Vendor ID
- Product ID
- Approved By
- Approval Timestamp

2. USB Log Table

Maintains records of USB connection and verification events.

- Log ID
- Event Timestamp
- Serial Number
- Vendor ID
- Product ID
- Status
- Reason

Getting Started

Prerequisites

- Python installed on your computer
- Arduino IDE
- ESP32 development board
- USB cable
- SQL database environment
- Visual Studio Code (recommended)

Installation

1. Clone the repository

git clone https://github.com/krishnakarnikat2025/PortWitness.git

2. Navigate to the project directory

cd PortWitness

3. Install the required Python dependencies

Install the dependencies specified by the project before running the application.

4. Configure the database

- Create the database.
- Execute the SQL commands provided in "SQL DATABASE".
- Configure the database connection in the application.

5. Upload the ESP32 firmware

- Open "Portwitness Esp32.ino" in Arduino IDE.
- Select the appropriate ESP32 board and COM port.
- Upload the firmware.

6. Run the application

Run the host-side agent and dashboard using the configured Python environment.

python agent.py

python dashboard.py

Note: Configure the database credentials, serial port, and other project-specific settings before execution.

Future Enhancements

- Advanced USB device fingerprinting.
- Improved detection of suspicious USB devices.
- Enhanced administrator authentication and authorization.
- Real-time security alerts and notifications.
- Detailed device activity analytics.
- Improved scalability and centralized device management.

Project Objective

The primary objective of PortWitness is to strengthen USB security through hardware-assisted device identification, whitelist-based verification, and centralized monitoring.

By combining embedded systems, Python-based software, and database management, PortWitness explores a practical approach to improving USB device security.

---

PortWitness – Secure Access. Smarter Control.

Developed as a hardware–software integration project exploring USB security and embedded systems.
