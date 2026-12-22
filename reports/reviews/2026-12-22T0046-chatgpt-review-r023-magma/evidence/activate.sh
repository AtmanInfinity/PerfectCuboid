# Source this file in Bash after installing the tools beside it or set CUBOID_TOOLS.
CUBOID_TOOLS="${CUBOID_TOOLS:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/cuboid-tools}"
export PATH="$CUBOID_TOOLS/pari/bin:$CUBOID_TOOLS/lean/bin:$PATH"
export LD_LIBRARY_PATH="$CUBOID_TOOLS/pari/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
