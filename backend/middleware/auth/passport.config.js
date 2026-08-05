const passport = require("passport");
const GoogleStrategy = require("passport-google-oauth20").Strategy;
const Student = require("../../db/models/Student.model");

passport.use(
  new GoogleStrategy(
    {
      // DEVELOPER: set GOOGLE_CLIENT_ID in backend/.env
      clientID: process.env.GOOGLE_CLIENT_ID,
      // DEVELOPER: set GOOGLE_CLIENT_SECRET in backend/.env
      clientSecret: process.env.GOOGLE_CLIENT_SECRET,
      // DEVELOPER: set GOOGLE_CALLBACK_URL in backend/.env
      callbackURL: process.env.GOOGLE_CALLBACK_URL,
    },
    async (_accessToken, _refreshToken, profile, done) => {
      try {
        let student = await Student.findOne({ googleId: profile.id });

        if (!student) {
          student = await Student.create({
            name: profile.displayName,
            email: profile.emails[0].value,
            googleId: profile.id,
            authProvider: "google",
          });
        }

        return done(null, student);
      } catch (err) {
        return done(err, null);
      }
    }
  )
);

module.exports = passport;
