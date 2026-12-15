set -e
for project in . ../HW_{4..11}
do
    (cd "$project" && ruff check && ruff format --check)
done
