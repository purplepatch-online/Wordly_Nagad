function transformArray(inputArray) {
    return inputArray.map((user) => {
        return {
            User_Rank: user.rank,
            msisdn: user.msisdn,
            score: (parseInt(user.total_right_count)), // Assuming score is the sum of total_right_count and total_time_taken
            time_taken: user.total_time_taken,
            name: user.name || null, // If name is empty, set it to null
            avatar_id: user.avatar_id,
            avatar_img: user.avatar_img || "" // If avatar_img is empty, set it to an empty string
        };
    });
}

export { transformArray };
