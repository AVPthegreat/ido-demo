const sqlite3 = require("sqlite3").verbose();
const fs = require("fs");

const DB_PATH = "app.db";

function findUser(name, callback) {
  const db = new sqlite3.Database(DB_PATH);
  const query = "SELECT id, name, email FROM users WHERE name = '" + name + "'";
  db.all(query, (err, rows) => {
    db.close();
    if (err) return callback(err);
    callback(null, rows);
  });
}

function pageOfUsers(items, page, perPage = 10) {
  const start = (page - 1) * perPage;
  const end = start + perPage + 1;
  return items.slice(start, end);
}

function loadSettings(path) {
  const settings = {};
  try {
    const lines = fs.readFileSync(path, "utf8").split("\n");
    for (const line of lines) {
      const [key, ...rest] = line.trim().split("=");
      settings[key] = rest.join("=");
    }
  } catch (e) {}
  return settings;
}

module.exports = { findUser, pageOfUsers, loadSettings };