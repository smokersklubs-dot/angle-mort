CREATE TABLE `studio_projects` (
	`owner_id` text PRIMARY KEY NOT NULL,
	`project_json` text NOT NULL,
	`revision` integer DEFAULT 0 NOT NULL,
	`created_at` text NOT NULL,
	`updated_at` text NOT NULL
);
