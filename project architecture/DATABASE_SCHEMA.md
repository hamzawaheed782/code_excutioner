# DATABASE SCHEMA — MongoDB Atlas

DB name: **`code-runner`**

## Collection: `students`
| Field       | Type     | Notes                                      |
|-------------|----------|---------------------------------------------|
| `_id`       | ObjectId | auto                                        |
| `name`      | String   | required                                    |
| `email`     | String   | required, unique                            |
| `password`  | String   | bcrypt hash; absent/null for Google-only accounts |
| `googleId`  | String   | present if account created/linked via Google OAuth |
| `authProvider` | String | `"local"` \| `"google"`                   |
| `createdAt` | Date     | default now                                 |
| `updatedAt` | Date     | default now                                 |

## Collection: `student_submissions`
| Field         | Type     | Notes                                                    |
|---------------|----------|-----------------------------------------------------------|
| `_id`         | ObjectId | auto                                                       |
| `student_id`  | ObjectId | ref → `students._id`, indexed                             |
| `code`        | String   | source code submitted                                     |
| `language`    | String   | e.g. `"python"`, `"cpp"` — maps to Judge0 `language_id`    |
| `language_id` | Number   | Judge0 language id used for the run                        |
| `stdin`       | String   | optional program input                                     |
| `output`      | String   | stdout/stderr returned by Judge0                            |
| `status`      | String   | e.g. `"Accepted"`, `"Runtime Error"`, `"Compilation Error"` |
| `time_taken`  | Number   | seconds (from Judge0 response)                             |
| `memory_used` | Number   | KB (from Judge0 response)                                  |
| `createdAt`   | Date     | default now — **used to sort history, newest first**       |

### Indexes to create
- `student_submissions`: `{ student_id: 1, createdAt: -1 }` — fast, pre-sorted history lookups per user
- `students`: `{ email: 1 }` unique
