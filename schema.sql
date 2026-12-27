CREATE DATABASE IF NOT EXISTS finsight;
USE finsight;

CREATE TABLE `companies` (
  `company_id` int NOT NULL AUTO_INCREMENT,
  `symbol` varchar(20) NOT NULL,
  `name` varchar(100) NOT NULL,
  `sector` varchar(50) NOT NULL,
  PRIMARY KEY (`company_id`),
  UNIQUE KEY `symbol` (`symbol`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `investors` (
  `investor_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  PRIMARY KEY (`investor_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `portfolios` (
  `portfolio_id` int NOT NULL AUTO_INCREMENT,
  `investor_id` int NOT NULL,
  `name` varchar(100) NOT NULL,
  PRIMARY KEY (`portfolio_id`),
  KEY `investor_id` (`investor_id`),
  CONSTRAINT `portfolios_ibfk_1` FOREIGN KEY (`investor_id`) REFERENCES `investors` (`investor_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `stock_prices` (
  `company_id` int NOT NULL,
  `price_date` date NOT NULL,
  `close_price` decimal(12,2) NOT NULL,
  `volume` bigint NOT NULL,
  PRIMARY KEY (`company_id`,`price_date`),
  CONSTRAINT `stock_prices_ibfk_1` FOREIGN KEY (`company_id`) REFERENCES `companies` (`company_id`),
  CONSTRAINT `stock_prices_chk_1` CHECK ((`close_price` > 0)),
  CONSTRAINT `stock_prices_chk_2` CHECK ((`volume` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `benchmark_prices` (
  `price_date` date NOT NULL,
  `close_value` decimal(12,2) NOT NULL,
  PRIMARY KEY (`price_date`),
  CONSTRAINT `benchmark_prices_chk_1` CHECK ((`close_value` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `holdings` (
  `portfolio_id` int NOT NULL,
  `company_id` int NOT NULL,
  `quantity` int NOT NULL,
  `avg_buy_price` decimal(12,2) NOT NULL,
  PRIMARY KEY (`portfolio_id`,`company_id`),
  KEY `company_id` (`company_id`),
  CONSTRAINT `holdings_ibfk_1` FOREIGN KEY (`portfolio_id`) REFERENCES `portfolios` (`portfolio_id`),
  CONSTRAINT `holdings_ibfk_2` FOREIGN KEY (`company_id`) REFERENCES `companies` (`company_id`),
  CONSTRAINT `holdings_chk_1` CHECK ((`quantity` > 0)),
  CONSTRAINT `holdings_chk_2` CHECK ((`avg_buy_price` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `transactions` (
  `transaction_id` int NOT NULL AUTO_INCREMENT,
  `portfolio_id` int NOT NULL,
  `company_id` int NOT NULL,
  `txn_type` enum('BUY','SELL') NOT NULL,
  `quantity` int NOT NULL,
  `price` decimal(12,2) NOT NULL,
  `txn_date` date NOT NULL,
  PRIMARY KEY (`transaction_id`),
  KEY `portfolio_id` (`portfolio_id`),
  KEY `company_id` (`company_id`),
  CONSTRAINT `transactions_ibfk_1` FOREIGN KEY (`portfolio_id`) REFERENCES `portfolios` (`portfolio_id`),
  CONSTRAINT `transactions_ibfk_2` FOREIGN KEY (`company_id`) REFERENCES `companies` (`company_id`),
  CONSTRAINT `transactions_chk_1` CHECK ((`quantity` > 0)),
  CONSTRAINT `transactions_chk_2` CHECK ((`price` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

