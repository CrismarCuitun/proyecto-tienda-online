CREATE DATABASE  IF NOT EXISTS `tienda_online` /*!40100 DEFAULT CHARACTER SET utf8mb3 */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `tienda_online`;
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: tienda_online
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `categoria`
--

DROP TABLE IF EXISTS `categoria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `categoria` (
  `id_categoria` varchar(10) NOT NULL,
  `nombre_categoria` varchar(50) NOT NULL,
  `descripcion_categoria` text,
  PRIMARY KEY (`id_categoria`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `categoria`
--

LOCK TABLES `categoria` WRITE;
/*!40000 ALTER TABLE `categoria` DISABLE KEYS */;
INSERT INTO `categoria` VALUES ('M_01','Ropa Mujer','Blusas, vestidos, faldas, pantalones y conjuntos para mujer'),('M_02','Bolsos','Bolsos de mano, crossbody, tote y mochilas para mujer'),('M_03','Acero Inox','Joyería de acero inoxidable: collares, arracadas, anillos y pulseras');
/*!40000 ALTER TABLE `categoria` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cliente`
--

DROP TABLE IF EXISTS `cliente`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cliente` (
  `id_cliente` varchar(10) NOT NULL,
  `nombre_apellido` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `direccion` text,
  `fecha_registro` date DEFAULT NULL,
  `rol` enum('administrador','cliente') NOT NULL DEFAULT 'cliente',
  `activo` tinyint(1) NOT NULL DEFAULT '1',
  `creado_en` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id_cliente`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cliente`
--

LOCK TABLES `cliente` WRITE;
/*!40000 ALTER TABLE `cliente` DISABLE KEYS */;
INSERT INTO `cliente` VALUES ('A_01','Dannielyn Cuitun','dannielyncrismarcuitunflores@gmail.com','asu78','9992321582','Calle 60 #450 Col. Centro, Mérida','2026-11-17','administrador',1,'2026-11-17 16:55:41'),('C_01','Carlos Ramírez','carlos.ramirez@email.com','hash_password_1','5551234567','Calle 10 #20 Col. Centro','2026-01-15','cliente',1,'2026-11-17 16:04:10'),('C_02','Ana López','ana.lopez@email.com','scrypt:32768:8:1$0zZW19GenSLijvUD$8822d4abaa8c8958af20a404fe6794842492cf862fed143c0be05cac002028aed0c3f28d08ed98168a5ba2c0be5dcf022b4877926e0809347875acda0587bdf9','5559876543','Av. Reforma #45','2026-02-01','cliente',1,'2026-11-17 16:04:10'),('C_1A36C5EB','Jaqueline','jaqui@email.com','scrypt:32768:8:1$zzzAdaxjGeFZtug7$ecdafdb34034bd6ee72b5cc287dc2cf5fcd6de20d417d4b98dcce27919e0e26a7d0f52ab20f5eef360dcc6b35676f286482415902cace41bab276d9f9a207c9b','9893456234','Calle 15','2026-11-23','cliente',1,'2026-11-23 18:33:45'),('C_1C1FF8C2','Iliana Canche','iliana.flores@email.com','scrypt:32768:8:1$ey33AXhJrwBbB5P7$3cbf324511e9ae0358f54dfcef01125d4269269ba2219717af52e5083a7967d0a1a0611625922e648efa6553d02528fb09ec76a00ed6269b0c4adfa16985b581','9991565987','Calle 13','2026-11-29','cliente',1,'2026-11-29 18:30:59'),('C_2467D833','Azael Chim','azaelchim@gmail.com','scrypt:32768:8:1$uAhpRWlgNMRA9X5R$c829b0ceb99d59a75dee57977139017e76236524afdc5f66de23b7b1f8049c80e68e5798adf411e4611b778b3d189aeec493897228296f7af24862d3744b11e3','9987456345','Calle 22','2026-11-26','cliente',1,'2026-11-26 23:25:42'),('C_E261FB81','Gabriel Cuitun','gabriel.flores@email.com','scrypt:32768:8:1$a72YwMRW71xKlhq0$bd617089c044cb679875c8addca52c0e300e7b119f791a2e1cb54c92ecc76b5391f884524f1ffc3256f32ce92b0447108623cd2318bb55d610d8c9e990b1f63f','9896773343','calle 26','2026-11-29','cliente',1,'2026-11-30 05:03:06');
/*!40000 ALTER TABLE `cliente` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pagos`
--

DROP TABLE IF EXISTS `pagos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pagos` (
  `idpagos` varchar(10) NOT NULL,
  `metodo_pago` varchar(50) DEFAULT NULL,
  `estado_pago` varchar(50) DEFAULT NULL,
  `fecha_de_pago` date DEFAULT NULL,
  `cliente_idcliente` varchar(10) DEFAULT NULL,
  PRIMARY KEY (`idpagos`),
  KEY `fk_pagos_cliente` (`cliente_idcliente`),
  CONSTRAINT `fk_pagos_cliente` FOREIGN KEY (`cliente_idcliente`) REFERENCES `cliente` (`id_cliente`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pagos`
--

LOCK TABLES `pagos` WRITE;
/*!40000 ALTER TABLE `pagos` DISABLE KEYS */;
INSERT INTO `pagos` VALUES ('PG2514ECFD','OXXO','Pendiente','2026-11-29','C_2467D833'),('PG397438C2','Transferencia SPEI','Pagado','2026-11-28','C_02'),('PG3C64CECD','Transferencia SPEI','Pendiente','2026-11-28','C_02'),('PG58781409','PayPal','Pagado','2026-11-29','C_01'),('PG6892F878','Transferencia SPEI','Pendiente','2026-11-29','C_2467D833'),('PGBCEA25B5','PayPal','Pagado','2026-11-28','C_02'),('PGF9E2A1B4','Tarjeta','Pagado','2026-11-27','C_02'),('PGFCF98B19','PayPal','Pagado','2026-11-29','C_1C1FF8C2');
/*!40000 ALTER TABLE `pagos` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `producto`
--

DROP TABLE IF EXISTS `producto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `producto` (
  `id_producto` varchar(10) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `descripcion` text,
  `precio` decimal(10,2) NOT NULL,
  `stock` int NOT NULL,
  `id_categoria` varchar(10) NOT NULL,
  PRIMARY KEY (`id_producto`),
  KEY `id_categoria_idx` (`id_categoria`),
  CONSTRAINT `id_categoria` FOREIGN KEY (`id_categoria`) REFERENCES `categoria` (`id_categoria`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `producto`
--

LOCK TABLES `producto` WRITE;
/*!40000 ALTER TABLE `producto` DISABLE KEYS */;
INSERT INTO `producto` VALUES ('PRD_01','Blusa','Blusa ligera de tela suave para dama',390.00,30,'M_01'),('PRD_02','Vestido Casual','Vestido midi cómodo para uso diario',680.00,3,'M_01'),('PRD_04','Pantalón Palazzo','Pantalón fluido de cintura alta para mujer',620.00,14,'M_01'),('PRD_06','Cardigan Ligero','Suéter abierto ideal para clima fresco',460.00,18,'M_01'),('PRD_07','Top Satinado','Top de cuello alto con acabado satinado',350.00,21,'M_01'),('PRD_08','Short de Mezclilla','Short casual de tiro alto para mujer',420.00,25,'M_01'),('PRD_09','Vestido de Noche','Vestido largo elegante para eventos',980.00,12,'M_01'),('PRD_10','Jumpsuit Casual','Enterizo cómodo de una pieza',740.00,14,'M_01'),('PRD_11','Bolso de Mano','Bolso estructurado para uso diario',620.00,15,'M_02'),('PRD_12','Bolso Cruzado','Crossbody práctico y ligero para salida',500.00,17,'M_02'),('PRD_13','Bolso Tote','Bolso amplio ideal para trabajo y compras',690.00,14,'M_02'),('PRD_14','Mini Bag','Bolso compacto de estilo moderno',450.00,19,'M_02'),('PRD_15','Mochila Bolso','Diseño versátil tipo bolsa con tirantes',660.00,13,'M_02'),('PRD_16','Collar Minimalista','Dije delicado en acero inoxidable',280.00,25,'M_03'),('PRD_17','Arracadas Clásicas','Arracadas medianas de acero inoxidable',240.00,30,'M_03'),('PRD_18','Anillo Ajustable','Anillo elegante de acero inoxidable',210.00,28,'M_03'),('PRD_19','Pulsera Esclava','Pulsera rígida de acero inoxidable',320.00,20,'M_03'),('PRD_20','Set Cadena y Aretes','Juego combinable de acero inoxidable',390.00,18,'M_03'),('PRD_21','Vestido de dia','Vestido casual de dia',350.00,24,'M_01'),('PRD_30','VESTIDO prueba','crear nuevo producto',300.00,45,'M_01');
/*!40000 ALTER TABLE `producto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tyc`
--

DROP TABLE IF EXISTS `tyc`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tyc` (
  `id_TyC` varchar(10) NOT NULL,
  `color` varchar(50) NOT NULL,
  `stock` int NOT NULL,
  `talla` varchar(20) NOT NULL,
  `total` decimal(10,2) NOT NULL,
  `id_producto` varchar(10) NOT NULL,
  PRIMARY KEY (`id_TyC`),
  KEY `id_producto_idx` (`id_producto`),
  CONSTRAINT `id_producto` FOREIGN KEY (`id_producto`) REFERENCES `producto` (`id_producto`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tyc`
--

LOCK TABLES `tyc` WRITE;
/*!40000 ALTER TABLE `tyc` DISABLE KEYS */;
INSERT INTO `tyc` VALUES ('TYC_01','Verde',30,'CH, M, G',390.00,'PRD_01'),('TYC_02','Negro',15,'CH, M, G',680.00,'PRD_02'),('TYC_04','Beige',16,'CH, M, G',620.00,'PRD_04'),('TYC_06','Crema',18,'CH, M, G',460.00,'PRD_06'),('TYC_07','Champagne',22,'CH, M, G',350.00,'PRD_07'),('TYC_08','Azul Claro',25,'CH, M, G',420.00,'PRD_08'),('TYC_09','Esmeralda',12,'CH, M, G',980.00,'PRD_09'),('TYC_10','Terracota',14,'CH, M, G',740.00,'PRD_10'),('TYC_11','Negro, Blanco',15,'',620.00,'PRD_11'),('TYC_12','Negro',17,'',500.00,'PRD_12'),('TYC_13','Café',14,'',690.00,'PRD_13'),('TYC_14','Café',19,'',450.00,'PRD_14'),('TYC_15','Negro',13,'',660.00,'PRD_15'),('TYC_16','Dorado, Plateado',25,'',280.00,'PRD_16'),('TYC_17','Plateado, Dorado',30,'',240.00,'PRD_17'),('TYC_18','Dorado, Plateado',28,'',210.00,'PRD_18'),('TYC_19','Plateado, Dorado',20,'',320.00,'PRD_19'),('TYC_20','Dorado, Plateado',18,'',390.00,'PRD_20');
/*!40000 ALTER TABLE `tyc` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ventas`
--

DROP TABLE IF EXISTS `ventas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ventas` (
  `idventas` varchar(10) NOT NULL,
  `fecha_pedido` date DEFAULT NULL,
  `estado_pedido` varchar(50) DEFAULT NULL,
  `total` decimal(10,2) DEFAULT NULL,
  `pagos_idpagos` varchar(10) DEFAULT NULL,
  PRIMARY KEY (`idventas`),
  KEY `fk_ventas_pagos` (`pagos_idpagos`),
  CONSTRAINT `fk_ventas_pagos` FOREIGN KEY (`pagos_idpagos`) REFERENCES `pagos` (`idpagos`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ventas`
--

LOCK TABLES `ventas` WRITE;
/*!40000 ALTER TABLE `ventas` DISABLE KEYS */;
INSERT INTO `ventas` VALUES ('VT14C23609','2026-11-28','Pendiente prueba',970.00,'PG397438C2'),('VT2C20E358','2026-11-29','Confirmado',350.00,'PG6892F878'),('VT3BB08C4D','2026-11-28','Confirmado',680.00,'PG3C64CECD'),('VT462D11F4','2026-11-29','Confirmado',390.00,'PGFCF98B19'),('VT5128D7F0','2026-11-29','Confirmado',490.00,'PG2514ECFD'),('VT934DD694','2026-11-27','Confirmado',390.00,'PGF9E2A1B4'),('VTA50F7EA2','2026-11-28','Confirmado',620.00,'PGBCEA25B5'),('VTB3D95C2B','2026-11-29','Confirmado',680.00,'PG58781409'),('VT_01','2026-11-29','Confirmado',450.00,'PG397438C2');
/*!40000 ALTER TABLE `ventas` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-30  9:50:50
