import { recordTake } from "../../../lib/project-store";
import { privateJson, readJsonBody, requireRequestUser, routeError } from "../../../lib/request-helpers";

export const dynamic = "force-dynamic";

export async function POST(request: Request) {
  try {
    const userId = requireRequestUser(request);
    const result = await recordTake(userId, await readJsonBody(request));
    return privateJson(result, 201, result.revision);
  } catch (error) { return routeError(error); }
}
