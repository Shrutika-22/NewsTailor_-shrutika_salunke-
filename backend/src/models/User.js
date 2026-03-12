const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');

const userSchema = new mongoose.Schema(
  {
    username: {
      type: String,
      required: [true, 'Username is required'],
      unique: true,
      trim: true,
      minlength: [3, 'Username must be at least 3 characters'],
      maxlength: [30, 'Username cannot exceed 30 characters'],
    },
    email: {
      type: String,
      required: [true, 'Email is required'],
      unique: true,
      trim: true,
      lowercase: true,
      match: [/^\S+@\S+\.\S+$/, 'Please provide a valid email'],
    },
    passwordHash: {
      type: String,
      required: [true, 'Password is required'],
    },
    preferences: {
      topics: {
        type: [String],
        default: [],
        enum: ['politics', 'technology', 'sports', 'health', 'science', 'business', 'entertainment'],
      },
      sources: {
        type: [String],
        default: [],
      },
      politicalLean: {
        type: String,
        default: 'center',
        enum: ['left', 'center-left', 'center', 'center-right', 'right'],
      },
    },
    interactionCount: {
      type: Number,
      default: 0,
      min: 0,
    },
    coldStartComplete: {
      type: Boolean,
      default: false,
    },
    weights: {
      cfWeight: {
        type: Number,
        default: 0.7,
        min: 0,
        max: 1,
      },
      cbfWeight: {
        type: Number,
        default: 0.3,
        min: 0,
        max: 1,
      },
    },
    lastActive: {
      type: Date,
      default: Date.now,
    },
  },
  {
    timestamps: true,
    toJSON: { virtuals: true },
    toObject: { virtuals: true },
  }
);

userSchema.virtual('interactionRate').get(function () {
  if (!this.createdAt) return 0;
  const daysSinceSignup = (Date.now() - this.createdAt.getTime()) / (1000 * 60 * 60 * 24);
  if (daysSinceSignup < 1) return this.interactionCount;
  return parseFloat((this.interactionCount / daysSinceSignup).toFixed(2));
});

userSchema.pre('save', async function (next) {
  if (!this.isModified('passwordHash')) return next();
  if (this.passwordHash && !this.passwordHash.startsWith('$2b$')) {
    const salt = await bcrypt.genSalt(10);
    this.passwordHash = await bcrypt.hash(this.passwordHash, salt);
  }
  next();
});

userSchema.methods.comparePassword = async function (plaintext) {
  return bcrypt.compare(plaintext, this.passwordHash);
};

userSchema.index({ username: 1 }, { unique: true });
userSchema.index({ email: 1 }, { unique: true });

module.exports = mongoose.model('User', userSchema);
