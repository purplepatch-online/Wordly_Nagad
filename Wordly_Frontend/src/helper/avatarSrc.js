import { baseUrl } from '../App';

export const getProfileAvatarSrc = (imageUrl=null,avatarId=1) => {
  if (imageUrl) {
    return `${baseUrl}${imageUrl}`;
  }
  return require(`../assets/avatar/avatar${avatarId || 1}.png`);
};

export const getLeaderboardAvatarSrc = (imageUrl=null,avatarId=1) => {
  if (imageUrl) {
    return `${baseUrl}/media/${imageUrl}`;
  }
  return require(`../assets/avatar/avatar${avatarId || 1}.png`);
};