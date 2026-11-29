// Latihan Bab 4

db = db.getSiblingDB("perpustakaan");
const tampil = (judul, hasil) => { print("\n== " + judul); printjson(hasil); };

//  Create 
db.books.insertOne({ judul: "Buku Percobaan", penulis: "Tester", tahun: 2024,
                     kategori: "Umum", stok: 1, created_at: new Date() });

//  Read 
tampil("kategori Novel",
  db.books.find({ kategori: "Novel" }, { judul: 1, _id: 0 }).toArray());

tampil("tahun >= 2020, urut terbaru, 2 teratas",
  db.books.find({ tahun: { $gte: 2020 } }, { judul: 1, tahun: 1, _id: 0 })
          .sort({ tahun: -1 }).limit(2).toArray());

tampil("$in: Novel atau Sains",
  db.books.find({ kategori: { $in: ["Novel", "Sains"] } }, { judul: 1, kategori: 1, _id: 0 }).toArray());

tampil("$or: stok 0 atau terbit sebelum 1990",
  db.books.find({ $or: [{ stok: 0 }, { tahun: { $lt: 1990 } }] }, { judul: 1, stok: 1, tahun: 1, _id: 0 }).toArray());

tampil("$regex: judul mengandung 'python' (tidak peduli huruf besar/kecil)",
  db.books.find({ judul: { $regex: "python", $options: "i" } }, { judul: 1, _id: 0 }).toArray());

tampil("$exists: dokumen yang punya field tag (jumlah)",
  db.books.countDocuments({ tag: { $exists: true } }));

//  Update 
db.books.updateOne({ judul: "Laskar Pelangi" }, { $set: { stok: 4 } });
tampil("Laskar Pelangi setelah update stok",
  db.books.findOne({ judul: "Laskar Pelangi" }, { judul: 1, stok: 1, _id: 0 }));

//  Delete 
db.books.deleteOne({ judul: "Buku Percobaan" });
tampil("jumlah buku setelah deleteOne", db.books.countDocuments());

//  Agregasi 
try {
  tampil("agregasi per kategori",
    db.books.aggregate([
      { $group: { _id: "$kategori", jumlah_judul: { $sum: 1 },
                  total_stok: { $sum: "$stok" }, rata_tahun: { $avg: "$tahun" } } },
      { $sort: { jumlah_judul: -1, _id: 1 } }
    ]).toArray());
} catch (e) {
  
  print("\n($avg tidak tersedia di server ini, rekap dihitung manual dari find())");
  const rekap = {};
  db.books.find({}, { kategori: 1, stok: 1, tahun: 1 }).forEach(b => {
    const r = rekap[b.kategori] || (rekap[b.kategori] = { jumlah_judul: 0, total_stok: 0, total_tahun: 0 });
    r.jumlah_judul += 1; r.total_stok += b.stok; r.total_tahun += b.tahun;
  });
  const hasil = Object.entries(rekap)
    .map(([k, v]) => ({ _id: k, jumlah_judul: v.jumlah_judul, total_stok: v.total_stok,
                        rata_tahun: Math.round(v.total_tahun / v.jumlah_judul * 10) / 10 }))
    .sort((a, b) => b.jumlah_judul - a.jumlah_judul || a._id.localeCompare(b._id));
  tampil("agregasi per kategori", hasil);
}

db.books.updateOne({ judul: "Laskar Pelangi" }, { $set: { stok: 3 } });
