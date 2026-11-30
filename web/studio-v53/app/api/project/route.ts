import { getProject, replaceProject } from "../../../lib/project-store";
import { putProjectSchema, validateInput } from "../../../lib/project-schema";
import { privateJson, readJsonBody, requireRequestUser, routeError } from "../../../lib/request-helpers";

export const dynamic = "force-dynamic";

export async function GET(request: Request) {
  try {
    const userId = requireRequestUser(request);
    const result = await getProject(userId);
    return privateJson(result, 200, result.revision);
  } catch (error) { return routeError(error); }
}

export async function PUT(request: Request) {
  try {
    const userId = requireRequestUser(request);
    const input = validateInput(putProjectSchema, await readJsonBody(request));
    const result = await replaceProject(userId, input.project, input.expectedRevision);
    return privateJson(result, 200, result.revision);
  } catch (error) { return routeError(error); }
}
