const mongoose = require('mongoose');
const User = require('./src/models/User');
const { MONGO_URI } = require('./src/config/env');

const reset = async () => {
  try {
    await mongoose.connect(MONGO_URI);
    const user = await User.findOne({ email: 'abc@gmail.com' });
    if (!user) {
      console.log('User not found');
      process.exit(1);
    }
    user.passwordHash = 'password123'; // The pre-save hook handles hashing
    await user.save();
    console.log('Password reset successfully to: password123');
    process.exit(0);
  } catch (e) {
    console.error(e);
    process.exit(1);
  }
};

reset();
