const express = require("express");
const fs = require("fs");
const path = require("path");
const { randomUUID } = require("crypto");

const app = express();
const PORT = 3000;

const dataDir = path.join(__dirname, "..", "data");
const eventFile = path.join(dataDir, "events.jsonl");

if (!fs.existsSync(dataDir)) {
  fs.mkdirSync(dataDir);
}

if (!fs.existsSync(eventFile)) {
  fs.writeFileSync(eventFile, "");
}

app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

app.post("/track", (req, res) => {
  const event = {
    event_id: randomUUID(),
    timestamp: new Date().toISOString(),
    ...req.body,
  };

  console.log("TRACK EVENT:", event);

  fs.appendFileSync(eventFile, JSON.stringify(event) + "\n", "utf8");

  res.json({
    ok: true,
    saved_to: eventFile,
    event,
  });
});

app.get("/events", (req, res) => {
  if (!fs.existsSync(eventFile)) {
    return res.json([]);
  }

  const lines = fs
    .readFileSync(eventFile, "utf8")
    .split("\n")
    .filter(Boolean)
    .map((line) => JSON.parse(line));

  res.json(lines);
});

app.get("/health", (req, res) => {
  res.json({
    ok: true,
    eventFile,
  });
});

app.listen(PORT, () => {
  console.log(`Demo app running at http://localhost:${PORT}`);
  console.log(`Writing events to: ${eventFile}`);
});