db = db.getSiblingDB("perpustakaan");

//  1. validasi skema 
const skema = {
  $jsonSchema: {
    bsonType: "object",
    required: ["judul", "penulis", "tahun", "stok"],
    properties: {
      judul:   { bsonType: "string" },
      penulis: { bsonType: "string" },
      tahun:   { bsonType: "number", minimum: 1000 },
      stok:    { bsonType: "number", minimum: 0 }
    }
  }
};

if (!db.getCollectionNames().includes("books")) {
  db.createCollection("books");
}
try {
  db.runCommand({ collMod: "books", validator: skema });
  print("validator books: terpasang");
} catch (e) {
  print("validator dilewati: " + e.message);
}

//  2. index 
db.books.createIndex({ judul: 1 });
db.users.createIndex({ username: 1 }, { unique: true });

//  3. data awal 
db.books.deleteMany({});

const sekarang = new Date();
db.books.insertMany([
  { judul: "Bumi Manusia",            penulis: "Pramoedya Ananta Toer", tahun: 1980, kategori: "Novel",     stok: 2, tag: ["sejarah", "klasik"],        created_at: sekarang },
  { judul: "Laskar Pelangi",          penulis: "Andrea Hirata",         tahun: 2005, kategori: "Novel",     stok: 3, tag: ["pendidikan", "Belitung"],   created_at: sekarang },
  { judul: "Negeri 5 Menara",         penulis: "Ahmad Fuadi",           tahun: 2009, kategori: "Novel",     stok: 4, tag: ["pesantren"],                created_at: sekarang },
  { judul: "Perahu Kertas",           penulis: "Dee Lestari",           tahun: 2009, kategori: "Novel",     stok: 1, tag: ["romansa"],                  created_at: sekarang },
  { judul: "Belajar Python",          penulis: "Budi Santoso",          tahun: 2022, kategori: "Teknologi", stok: 5, tag: ["python", "pemula"],         created_at: sekarang },
  { judul: "Basis Data NoSQL",        penulis: "Siti Rahmawati",        tahun: 2021, kategori: "Teknologi", stok: 3, tag: ["mongodb", "nosql"],         created_at: sekarang },
  { judul: "Pemrograman Web Flask",   penulis: "Agus Prasetyo",         tahun: 2023, kategori: "Teknologi", stok: 4, tag: ["flask", "python"],          created_at: sekarang },
  { judul: "Jaringan Komputer Dasar", penulis: "Rina Wulandari",        tahun: 2019, kategori: "Teknologi", stok: 0, tag: ["jaringan"],                 created_at: sekarang },
  { judul: "Sapiens",                 penulis: "Yuval Noah Harari",     tahun: 2011, kategori: "Sejarah",   stok: 2, tag: ["evolusi", "manusia"],       created_at: sekarang },
  { judul: "Sejarah Indonesia Modern",penulis: "M. C. Ricklefs",        tahun: 1981, kategori: "Sejarah",   stok: 1, tag: ["indonesia"],                created_at: sekarang },
  { judul: "Guns, Germs, and Steel",  penulis: "Jared Diamond",         tahun: 1997, kategori: "Sejarah",   stok: 2, tag: ["peradaban"],                created_at: sekarang },
  { judul: "Kosmos",                  penulis: "Carl Sagan",            tahun: 1980, kategori: "Sains",     stok: 2, tag: ["astronomi"],                created_at: sekarang },
  { judul: "Sejarah Singkat Waktu",   penulis: "Stephen Hawking",       tahun: 1988, kategori: "Sains",     stok: 3, tag: ["fisika", "kosmologi"],      created_at: sekarang },
  { judul: "Filosofi Teras",          penulis: "Henry Manampiring",     tahun: 2018, kategori: "Filsafat",  stok: 6, tag: ["stoisisme"],                created_at: sekarang },
  { judul: "Atomic Habits",           penulis: "James Clear",           tahun: 2018, kategori: "Pengembangan Diri", stok: 4, tag: ["kebiasaan"],        created_at: sekarang }
]);

print("jumlah buku: " + db.books.countDocuments());
