export const errorHandler = async (err,_req,res,_next)=>{
    let error={ ...err};
    error.message= err.message;

    const statusCode= err.statusCode || 500;
    const errorCode =error.code || "INTERNAL_SERVER_ERROR";
    const message= 
    error.message || "Error Occured";
    res.status(statusCode).json({
        success: false,
        error: {code: errorCode, message},
    });
};