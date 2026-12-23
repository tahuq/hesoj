echo "deploying"
cd /srv/app
rev=`git rev-parse HEAD`
./build.sh "$rev"
