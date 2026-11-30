import { integer, sqliteTable, text } from "drizzle-orm/sqlite-core";

// The Site-scoped visitor ID is the authorization boundary for every query.
// Migrations own this table; request handlers never create or alter tables.
export const studioProjects = sqliteTable("studio_projects", {
  ownerId: text("owner_id").primaryKey(),
  projectJson: text("project_json").notNull(),
  revision: integer("revision").notNull().default(0),
  createdAt: text("created_at").notNull(),
  updatedAt: text("updated_at").notNull(),
});
