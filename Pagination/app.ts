import fastify, { FastifyRequest } from "fastify";
import { request } from "http";
import { title } from "process";
import { clearLine } from "readline";
import { Database } from "sqlite3";

const app = fastify({
  logger: true,
});

const db = new Database("./Chinook_Sqlite.sqlite", (err) => {
  if (err) {
    console.error("Error connecting to database:", err.message);
  } else {
    console.log("Connected to the SQLite database.");
  }
});
function queryDatabase(sql: string, params: any[] = []) {
  return new Promise((resolve, reject) => {
    db.all(sql, params, (err, rows) => {
      if (err) reject(err);
      else resolve(rows);
    });
  });
}
app.get("/health", async (_request, reply) => {
  reply.code(200).send({ message: "The service is Healthy" });
});

app.get("/items", async (request, reply) => {
  // get from the request the page, pageSize
  const { page, pageSize } = request.query as {
    page: number;
    pageSize: number;
  };

  if (pageSize <= 0)
    return reply.code(200).send({ message: "the size can't be 0" });
  const limit = pageSize;
  const offset = (page - 1) * pageSize;
  console.log(limit, offset);
  let data: any = await queryDatabase(
    `SELECT Title FROM Album LIMIT ${limit} OFFSET ${offset};`
  );
  let rows: any = await queryDatabase(`SELECT COUNT(*) AS total FROM Album`);
  let numberOfPages = Math.ceil((rows[0].total as number) / pageSize);
  reply.code(200).send(new PaginatedResponse(data,page,numberOfPages).json());
});

const start = async () => {
  app.listen({ port: 3000 }, (err, address) => {
    if (err) {
      console.error(err);
      process.exit(1);
    }
    console.log("Listening on ", address);
  });
};

class PaginatedResponse {
  data: any[];
  numberOfPages: number;
  page: number;
  constructor(data: any[], page: number, numberOfPages: number) {
    this.data = data;
    this.page = page;
    this.numberOfPages = numberOfPages;
  }
  json() {
    return {
      page: this.page,
      results: this.data,
      numberOfPages: this.numberOfPages,
      totalItems: this.data.length,
    };
  }
}

start();
