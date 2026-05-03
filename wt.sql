-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: May 04, 2026 at 01:19 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.1.25

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `wt`
--

-- --------------------------------------------------------

--
-- Table structure for table `detail_obat`
--

CREATE TABLE `detail_obat` (
  `id_detail_obat` int(11) NOT NULL,
  `id_transaksi` int(11) DEFAULT NULL,
  `id_obat` int(11) DEFAULT NULL,
  `jumlah` int(11) DEFAULT 0,
  `subtotal` decimal(12,2) DEFAULT 0.00
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `detail_obat`
--

INSERT INTO `detail_obat` (`id_detail_obat`, `id_transaksi`, `id_obat`, `jumlah`, `subtotal`) VALUES
(5, 5, 1, 4, 20000.00),
(6, 6, 3, 2, 6000.00),
(7, 7, 1, 3, 15000.00);

-- --------------------------------------------------------

--
-- Table structure for table `detail_rekmed`
--

CREATE TABLE `detail_rekmed` (
  `id_detail_rekmed` int(11) NOT NULL,
  `id_rawat_inap` int(11) DEFAULT NULL,
  `id_dokter` int(11) DEFAULT NULL,
  `id_perawat` int(11) DEFAULT NULL,
  `resep` text DEFAULT NULL,
  `umur` int(11) DEFAULT NULL,
  `tanggal_rekmed` date DEFAULT NULL,
  `keluhan` text DEFAULT NULL,
  `diagnosis` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `detail_rekmed`
--

INSERT INTO `detail_rekmed` (`id_detail_rekmed`, `id_rawat_inap`, `id_dokter`, `id_perawat`, `resep`, `umur`, `tanggal_rekmed`, `keluhan`, `diagnosis`) VALUES
(1, 1, 1, 1, 'Paracetamol 3x1', 35, '2026-04-01', 'Demam', 'Flu'),
(2, 2, 2, 2, 'Vitamin C 2x1', 40, '2026-04-02', 'Batuk', 'ISPA'),
(3, 3, 3, 3, 'Antibiotik 3x1', 25, '2026-04-03', 'Nyeri perut', 'Gastritis');

-- --------------------------------------------------------

--
-- Table structure for table `dokter`
--

CREATE TABLE `dokter` (
  `id_dokter` int(11) NOT NULL,
  `nama_dokter` varchar(100) DEFAULT NULL,
  `spesialis` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `dokter`
--

INSERT INTO `dokter` (`id_dokter`, `nama_dokter`, `spesialis`) VALUES
(1, 'Dr. Ahmad', 'Umum'),
(2, 'Dr. Rina', 'Anak'),
(3, 'Dr. Budi', 'Penyakit Dalam');

-- --------------------------------------------------------

--
-- Table structure for table `kasur`
--

CREATE TABLE `kasur` (
  `id_kasur` int(11) NOT NULL,
  `id_ruangan` int(11) DEFAULT NULL,
  `nomor_kasur` varchar(20) DEFAULT NULL,
  `status` enum('Kosong','Terisi') DEFAULT 'Kosong'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `kasur`
--

INSERT INTO `kasur` (`id_kasur`, `id_ruangan`, `nomor_kasur`, `status`) VALUES
(1, 1, 'K-01', 'Terisi'),
(2, 1, 'K-02', 'Kosong'),
(3, 2, 'K-03', 'Kosong'),
(4, 2, 'K-04', 'Terisi'),
(5, 3, 'K-05', 'Terisi'),
(6, 3, 'K-06', 'Terisi'),
(7, 4, 'K-07', 'Kosong'),
(8, 4, 'K-08', 'Kosong'),
(9, 5, 'K-09', 'Kosong'),
(10, 5, 'K-10', 'Kosong'),
(11, 6, 'K-11', 'Kosong'),
(12, 6, 'K-12', 'Kosong');

-- --------------------------------------------------------

--
-- Table structure for table `obat`
--

CREATE TABLE `obat` (
  `id_obat` int(11) NOT NULL,
  `nama_obat` varchar(100) DEFAULT NULL,
  `jenis_obat` varchar(50) DEFAULT NULL,
  `stok` int(11) DEFAULT 0,
  `harga` decimal(10,2) DEFAULT 0.00
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `obat`
--

INSERT INTO `obat` (`id_obat`, `nama_obat`, `jenis_obat`, `stok`, `harga`) VALUES
(1, 'Paracetamol', 'Tablet', 93, 5000.00),
(2, 'Amoxicillin', 'Kapsul', 40, 10000.00),
(3, 'Vitamin C', 'Tablet', 198, 3000.00);

-- --------------------------------------------------------

--
-- Table structure for table `pasien`
--

CREATE TABLE `pasien` (
  `nik` varchar(20) NOT NULL,
  `no_rekam_medis` varchar(20) DEFAULT NULL,
  `nama_pasien` varchar(100) DEFAULT NULL,
  `tanggal_lahir` date DEFAULT NULL,
  `jenis_kelamin` enum('Laki-laki','Perempuan') DEFAULT NULL,
  `alamat` text DEFAULT NULL,
  `tanggal_daftar` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `pasien`
--

INSERT INTO `pasien` (`nik`, `no_rekam_medis`, `nama_pasien`, `tanggal_lahir`, `jenis_kelamin`, `alamat`, `tanggal_daftar`) VALUES
('3201010101010001', 'RM001', 'Budi Santoso', '1990-05-10', 'Laki-laki', 'Bandung', '2026-04-01'),
('3201010101010002', 'RM002', 'Siti Aminah', '1985-08-20', 'Perempuan', 'Cimahi', '2026-04-02'),
('3201010101010003', 'RM003', 'Andi Saputra', '2000-01-15', 'Laki-laki', 'Garut', '2026-04-03'),
('3277030711080004', 'RM004', 'Reva Arkanti', '2008-01-04', 'Perempuan', 'Jl.Hatta', '2026-05-04'),
('3277030711080005', 'RM005', 'Riza Rahadi', '2005-01-05', 'Laki-laki', 'Jl.Soekrno', '2026-05-04'),
('3277030711080006', 'RM006', 'Rahadi', '2026-05-03', 'Laki-laki', 'Jl.Soekrno', '2026-05-03'),
('3277030711080007', 'RM007', 'Dewa', '2015-02-04', 'Laki-laki', 'Jl.Hatta', '2026-05-04');

-- --------------------------------------------------------

--
-- Table structure for table `perawat`
--

CREATE TABLE `perawat` (
  `id_perawat` int(11) NOT NULL,
  `nama_perawat` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `perawat`
--

INSERT INTO `perawat` (`id_perawat`, `nama_perawat`) VALUES
(1, 'Perawat Sari'),
(2, 'Perawat Dewi'),
(3, 'Perawat Agus');

-- --------------------------------------------------------

--
-- Table structure for table `rawat_inap`
--

CREATE TABLE `rawat_inap` (
  `id_rawat_inap` int(11) NOT NULL,
  `id_pasien` varchar(20) DEFAULT NULL,
  `id_kasur` int(11) DEFAULT NULL,
  `tanggal_masuk` date DEFAULT NULL,
  `tanggal_keluar` date DEFAULT NULL,
  `jumlah_hari` int(11) DEFAULT 0,
  `biaya_kamar` decimal(12,2) DEFAULT 0.00,
  `status` enum('Dirawat','Pulang') DEFAULT 'Dirawat'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `rawat_inap`
--

INSERT INTO `rawat_inap` (`id_rawat_inap`, `id_pasien`, `id_kasur`, `tanggal_masuk`, `tanggal_keluar`, `jumlah_hari`, `biaya_kamar`, `status`) VALUES
(1, '3201010101010003', 6, '2026-05-04', NULL, 0, 0.00, 'Dirawat'),
(2, '3277030711080004', 4, '2026-05-04', NULL, 0, 0.00, 'Dirawat'),
(3, '3277030711080007', 1, '2026-05-04', NULL, 0, 0.00, 'Dirawat');

-- --------------------------------------------------------

--
-- Table structure for table `ruangan`
--

CREATE TABLE `ruangan` (
  `id_ruangan` int(11) NOT NULL,
  `nama_ruangan` varchar(100) DEFAULT NULL,
  `kelas` enum('Reguler','VIP','Premium') NOT NULL DEFAULT 'Reguler',
  `harga_per_malam` decimal(12,2) NOT NULL DEFAULT 0.00,
  `status` enum('Tersedia','Penuh') DEFAULT 'Tersedia'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `ruangan`
--

INSERT INTO `ruangan` (`id_ruangan`, `nama_ruangan`, `kelas`, `harga_per_malam`, `status`) VALUES
(1, 'Ruang Melati 1', 'Reguler', 150000.00, 'Tersedia'),
(2, 'Ruang Melati 2', 'Reguler', 150000.00, 'Tersedia'),
(3, 'Ruang Mawar 1', 'VIP', 350000.00, 'Tersedia'),
(4, 'Ruang Mawar 2', 'VIP', 350000.00, 'Tersedia'),
(5, 'Ruang Anggrek 1', 'Premium', 600000.00, 'Tersedia'),
(6, 'Ruang Anggrek 2', 'Premium', 600000.00, 'Tersedia');

-- --------------------------------------------------------

--
-- Table structure for table `tindakan_tambahan`
--

CREATE TABLE `tindakan_tambahan` (
  `id_tindakan` int(11) NOT NULL,
  `nama_tindakan` varchar(100) DEFAULT NULL,
  `keterangan` text DEFAULT NULL,
  `harga` decimal(10,2) DEFAULT 0.00
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `tindakan_tambahan`
--

INSERT INTO `tindakan_tambahan` (`id_tindakan`, `nama_tindakan`, `keterangan`, `harga`) VALUES
(1, 'Pemeriksaan Umum', 'Cek kondisi pasien', 50000.00),
(2, 'Infus', 'Pemasangan infus', 150000.00),
(3, 'Suntik', 'Pemberian obat suntik', 75000.00),
(4, 'Rontgen', 'Foto rontgen thorax', 200000.00),
(5, 'Lab Darah', 'Pemeriksaan darah rutin', 100000.00),
(6, 'EKG', 'Rekam jantung', 120000.00);

-- --------------------------------------------------------

--
-- Table structure for table `transaksi`
--

CREATE TABLE `transaksi` (
  `id_transaksi` int(11) NOT NULL,
  `id_pasien` varchar(20) DEFAULT NULL,
  `id_rawat_inap` int(11) DEFAULT NULL,
  `id_tindakan` int(11) DEFAULT NULL,
  `biaya_kamar` decimal(12,2) DEFAULT 0.00,
  `biaya_tindakan` decimal(12,2) DEFAULT 0.00,
  `total_biaya` decimal(12,2) DEFAULT 0.00,
  `metode_pembayaran` enum('Cash','Transfer Bank','BPJS','Asuransi') DEFAULT 'Cash',
  `keluhan` text DEFAULT NULL,
  `id_dokter` int(11) DEFAULT NULL,
  `tanggal` date DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `transaksi`
--

INSERT INTO `transaksi` (`id_transaksi`, `id_pasien`, `id_rawat_inap`, `id_tindakan`, `biaya_kamar`, `biaya_tindakan`, `total_biaya`, `metode_pembayaran`, `keluhan`, `id_dokter`, `tanggal`, `created_at`) VALUES
(5, '3201010101010003', 1, 2, 350000.00, 150000.00, 520000.00, 'Cash', NULL, NULL, '2026-05-04', '2026-05-04 04:58:36'),
(6, '3277030711080004', 2, 2, 150000.00, 150000.00, 306000.00, 'Cash', NULL, NULL, '2026-05-04', '2026-05-04 05:28:48'),
(7, '3277030711080007', 3, 4, 150000.00, 200000.00, 365000.00, 'Transfer Bank', '', NULL, '2026-05-04', '2026-05-04 05:48:21');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id_user` int(11) NOT NULL,
  `username` varchar(50) DEFAULT NULL,
  `password` varchar(100) DEFAULT NULL,
  `role` varchar(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id_user`, `username`, `password`, `role`) VALUES
(1, 'admin', 'admin123', 'admin'),
(2, 'dokter', 'dokter123', 'dokter'),
(3, 'perawat', 'perawat123', 'perawat'),
(5, 'Lu Siape mpruy', 'GGADMIN123', 'admin');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `detail_obat`
--
ALTER TABLE `detail_obat`
  ADD PRIMARY KEY (`id_detail_obat`),
  ADD KEY `id_transaksi` (`id_transaksi`),
  ADD KEY `id_obat` (`id_obat`);

--
-- Indexes for table `detail_rekmed`
--
ALTER TABLE `detail_rekmed`
  ADD PRIMARY KEY (`id_detail_rekmed`),
  ADD KEY `id_dokter` (`id_dokter`),
  ADD KEY `id_perawat` (`id_perawat`);

--
-- Indexes for table `dokter`
--
ALTER TABLE `dokter`
  ADD PRIMARY KEY (`id_dokter`);

--
-- Indexes for table `kasur`
--
ALTER TABLE `kasur`
  ADD PRIMARY KEY (`id_kasur`),
  ADD KEY `id_ruangan` (`id_ruangan`);

--
-- Indexes for table `obat`
--
ALTER TABLE `obat`
  ADD PRIMARY KEY (`id_obat`);

--
-- Indexes for table `pasien`
--
ALTER TABLE `pasien`
  ADD PRIMARY KEY (`nik`);

--
-- Indexes for table `perawat`
--
ALTER TABLE `perawat`
  ADD PRIMARY KEY (`id_perawat`);

--
-- Indexes for table `rawat_inap`
--
ALTER TABLE `rawat_inap`
  ADD PRIMARY KEY (`id_rawat_inap`),
  ADD KEY `id_pasien` (`id_pasien`),
  ADD KEY `id_kasur` (`id_kasur`);

--
-- Indexes for table `ruangan`
--
ALTER TABLE `ruangan`
  ADD PRIMARY KEY (`id_ruangan`);

--
-- Indexes for table `tindakan_tambahan`
--
ALTER TABLE `tindakan_tambahan`
  ADD PRIMARY KEY (`id_tindakan`);

--
-- Indexes for table `transaksi`
--
ALTER TABLE `transaksi`
  ADD PRIMARY KEY (`id_transaksi`),
  ADD KEY `id_pasien` (`id_pasien`),
  ADD KEY `fk_transaksi_dokter` (`id_dokter`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id_user`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `detail_obat`
--
ALTER TABLE `detail_obat`
  MODIFY `id_detail_obat` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `detail_rekmed`
--
ALTER TABLE `detail_rekmed`
  MODIFY `id_detail_rekmed` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `dokter`
--
ALTER TABLE `dokter`
  MODIFY `id_dokter` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `kasur`
--
ALTER TABLE `kasur`
  MODIFY `id_kasur` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT for table `obat`
--
ALTER TABLE `obat`
  MODIFY `id_obat` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `perawat`
--
ALTER TABLE `perawat`
  MODIFY `id_perawat` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `rawat_inap`
--
ALTER TABLE `rawat_inap`
  MODIFY `id_rawat_inap` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `ruangan`
--
ALTER TABLE `ruangan`
  MODIFY `id_ruangan` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT for table `tindakan_tambahan`
--
ALTER TABLE `tindakan_tambahan`
  MODIFY `id_tindakan` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT for table `transaksi`
--
ALTER TABLE `transaksi`
  MODIFY `id_transaksi` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id_user` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `detail_obat`
--
ALTER TABLE `detail_obat`
  ADD CONSTRAINT `dobat_ibfk_1` FOREIGN KEY (`id_transaksi`) REFERENCES `transaksi` (`id_transaksi`),
  ADD CONSTRAINT `dobat_ibfk_2` FOREIGN KEY (`id_obat`) REFERENCES `obat` (`id_obat`);

--
-- Constraints for table `detail_rekmed`
--
ALTER TABLE `detail_rekmed`
  ADD CONSTRAINT `rekmed_ibfk_1` FOREIGN KEY (`id_dokter`) REFERENCES `dokter` (`id_dokter`),
  ADD CONSTRAINT `rekmed_ibfk_2` FOREIGN KEY (`id_perawat`) REFERENCES `perawat` (`id_perawat`);

--
-- Constraints for table `kasur`
--
ALTER TABLE `kasur`
  ADD CONSTRAINT `kasur_ibfk_1` FOREIGN KEY (`id_ruangan`) REFERENCES `ruangan` (`id_ruangan`);

--
-- Constraints for table `transaksi`
--
ALTER TABLE `transaksi`
  ADD CONSTRAINT `fk_transaksi_dokter` FOREIGN KEY (`id_dokter`) REFERENCES `dokter` (`id_dokter`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
