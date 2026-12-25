# MAP Compliance Monitoring — Verified DDL Schema Reference (No Data Rows)
# Extracted strictly from map_compliance_final.sql CREATE TABLE definitions.
# Contains zero INSERT statements, zero client-derived records, and zero credentials.
# Note: No SQL FOREIGN KEY constraints are defined in the source database;
# all joins are performed logically in Python/pandas during data preparation.

CREATE DATABASE IF NOT EXISTS `map_compliance`
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE `map_compliance`;

CREATE TABLE `category_mapping_table` (
  `Category` text,
  `sub_category` text,
  `PL` text,
  `SKU` text
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `pl_table` (
  `PL` text,
  `SKU` text,
  `SUB_CATEGORY` text
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `price_list_table` (
  `PL` text,
  `SKU` text,
  `MAP` int DEFAULT NULL,
  `LPP` double DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `price_monitoring_table` (
  `SKU` text COLLATE utf8mb4_unicode_ci,
  `Violation_date` datetime DEFAULT NULL,
  `PL` text COLLATE utf8mb4_unicode_ci,
  `Category` text COLLATE utf8mb4_unicode_ci,
  `Sub_category` text COLLATE utf8mb4_unicode_ci,
  `Region` text COLLATE utf8mb4_unicode_ci,
  `Marketplace` text COLLATE utf8mb4_unicode_ci,
  `seller_name` text COLLATE utf8mb4_unicode_ci,
  `homologated_name` text COLLATE utf8mb4_unicode_ci,
  `MAP_Price` double DEFAULT NULL,
  `LPP` double DEFAULT NULL,
  `Advertised_price` double DEFAULT NULL,
  `Season` text COLLATE utf8mb4_unicode_ci,
  `Promotional_price` double DEFAULT NULL,
  `Screenshot` double DEFAULT NULL,
  `Live_link` double DEFAULT NULL,
  `Violation_Type` text COLLATE utf8mb4_unicode_ci
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `promotion_table` (
  `PL` text,
  `SKU` text,
  `Season` text,
  `Promotion` double DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `seller_mapping_table` (
  `Seller_Name` text COLLATE utf8mb4_unicode_ci,
  `Homologated_Name` text COLLATE utf8mb4_unicode_ci
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `seller_table` (
  `Seller_name` text COLLATE utf8mb4_unicode_ci,
  `SKU` text COLLATE utf8mb4_unicode_ci,
  `Region` text COLLATE utf8mb4_unicode_ci,
  `Advertised_price` double DEFAULT NULL,
  `Marketplace` text COLLATE utf8mb4_unicode_ci,
  `Screenshot` double DEFAULT NULL,
  `Live_link` double DEFAULT NULL,
  `Last time collected` datetime DEFAULT NULL,
  `Collection_date` datetime DEFAULT NULL,
  `Currency` text COLLATE utf8mb4_unicode_ci,
  `FX_rate_date` datetime DEFAULT NULL,
  `Exchange_Rate_to_INR` double DEFAULT NULL,
  `Advertised_price_INR` double DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE `sku_table` (
  `PN` text,
  `SKU` text
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `violation_table` (
  `SKU` text COLLATE utf8mb4_unicode_ci,
  `Violation_date` datetime DEFAULT NULL,
  `PL` text COLLATE utf8mb4_unicode_ci,
  `Category` text COLLATE utf8mb4_unicode_ci,
  `Sub_category` text COLLATE utf8mb4_unicode_ci,
  `Region` text COLLATE utf8mb4_unicode_ci,
  `Marketplace` text COLLATE utf8mb4_unicode_ci,
  `seller_name` text COLLATE utf8mb4_unicode_ci,
  `homologated_name` text COLLATE utf8mb4_unicode_ci,
  `MAP_Price` double DEFAULT NULL,
  `LPP` double DEFAULT NULL,
  `Advertised_price` double DEFAULT NULL,
  `Season` text COLLATE utf8mb4_unicode_ci,
  `Promotional_price` double DEFAULT NULL,
  `Screenshot` double DEFAULT NULL,
  `Live_link` double DEFAULT NULL,
  `Violation_Type` text COLLATE utf8mb4_unicode_ci
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
